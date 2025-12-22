import datetime
import subprocess
import docker
import logging as log

from ibm_container_registry.container_registry_v1 import ContainerRegistryV1
from ibm_code_engine_sdk.code_engine_v2 import CodeEngineV2, AppPatch, EnvVarPrototype
from ibm_cloud_sdk_core.authenticators import IAMAuthenticator
from dotenv import dotenv_values

log.basicConfig(level=log.INFO)


class CodeEngineDeployment:
    def __init__(self, api_key: str, project_id: str, registry_host: str, registry_resource_group: str, registry_namespace: str, cloud_acc_id: str):
        self.ibmcloud_api_key = api_key
        self.project_id = project_id
        self.registry_host = registry_host
        self.registry_namespace = registry_namespace
        self.registry_resource_group = registry_resource_group
        self.full_registry_path = f"{self.registry_host}/{registry_namespace}"

        # Code Engine client
        auth = IAMAuthenticator(
            apikey=self.ibmcloud_api_key, url='https://iam.cloud.ibm.com')
        self.ce = CodeEngineV2(authenticator=auth)
        self.ce.set_service_url(
            f"https://api.eu-de.codeengine.cloud.ibm.com/v2")

        # Container Registry client
        self.cr = ContainerRegistryV1(
            account=cloud_acc_id, authenticator=auth)
        self.cr.set_service_url(f"https://{self.registry_host}")

    def build_image(self, path: str, image_name: str, tag: str = "latest", buildargs={}) -> object:
        log.info(
            f"📦 Building Docker image '{image_name}' from '{path}'!")

        if buildargs:
            log.info(f"--> Using the following config! '{buildargs}'!")

        full_image = f"{self.full_registry_path}/{image_name}:{tag}"

        cmd = [
            "docker", "buildx", "build",
            "--platform", "linux/amd64",
            "--load",  # falls du das Image lokal verwenden willst
            "--tag", full_image,
            path
        ]

        if buildargs:
            for key, value in buildargs.items():
                cmd.extend(["--build-arg", f"{key}={value}"])

        return subprocess.run(cmd, check=True)

    def push_image(self, image_name: str, tag: str = "latest") -> str:
        full_image = f"{self.full_registry_path}/{image_name}:{tag}"
        log.info("Looking for existing namespaces...!")
        ns = self.cr.list_namespaces().get_result()
        log.info(f"Existing namespaces {ns}!")

        if self.registry_namespace not in ns:
            log.info(
                f"🗂️ Creating registry namespace '{self.registry_namespace}'")
            self.cr.create_namespace(
                name=self.registry_namespace, x_auth_resource_group=self.registry_resource_group)

        auth_config = {
            "username": "iamapikey",
            "password": self.ibmcloud_api_key
        }

        log.info(f"🚀 Pushing image to ICR: {full_image}")
        client = docker.from_env()
        for line in client.images.push(full_image, stream=True, decode=True, auth_config=auth_config):
            log.info(line)

        return full_image

    def deploy_image(self, image_name: str, tag: str, app_name: str, cpu="0.5", memory="1Gi", min_scale=1, max_scale=3, image_port: int = 8000, config_name: str = None):
        full_image = f"private.{self.full_registry_path}/{image_name}:{tag}"
        log.info(
            f"Deploying '{app_name}' from '{full_image}' to Code Engine project {self.project_id} / {config_name}")
        try:
            resp = self.ce.create_app(
                project_id=self.project_id,
                name=app_name,
                image_reference=full_image,
                scale_ephemeral_storage_limit=memory,
                scale_cpu_limit=cpu,
                scale_initial_instances=min_scale,
                scale_min_instances=min_scale,
                scale_max_instances=max_scale,
                image_port=image_port,
                run_env_variables=[EnvVarPrototype(
                    reference=config_name, type="config_map_full_reference")] if config_name else None
            ).get_result()
            log.info("✅ Application created")
        except Exception:
            log.warning("⚠️ App exists—updating instead")

            env_variables = [
                EnvVarPrototype(
                    type="literal",
                    key="UPDATE-TIMESTAMP",
                    name="UPDATE-TIMESTAMP",
                    value=datetime.datetime.now().isoformat() + 'Z')
            ]

            if config_name:
                env_variables.append(
                    EnvVarPrototype(
                        reference=config_name, type="config_map_full_reference")
                )

            resp = self.ce.update_app(
                project_id=self.project_id,
                name=app_name,
                if_match="*",
                app=AppPatch(
                    image_reference=full_image,
                    scale_ephemeral_storage_limit=memory,
                    scale_cpu_limit=cpu,
                    scale_initial_instances=min_scale,
                    scale_min_instances=min_scale,
                    scale_max_instances=max_scale,
                    image_port=image_port,
                    run_env_variables=env_variables
                )
            ).get_result()
            log.info("✅ Application updated")
        print(f"Printing {resp}!")
        return resp

    def create_config(self, name: str, data: dict = {}, env_file: str = ""):
        log.info("🧠 Create/Update Config in CodeEngine")
        result = self.ce.list_config_maps(
            project_id=self.project_id).get_result()
        config_maps = []
        if result and result["config_maps"]:
            config_maps = [map["name"] for map in result["config_maps"]]

        if env_file:
            env_data = dotenv_values(env_file)
            data.update(env_data)

        if not data:
            log.error("❌ No data provided!")
            return False

        if name not in config_maps:
            log.info(f"✅ Creating config {name} with {data}!")
            result = self.ce.create_config_map(
                project_id=self.project_id, name=name, data=data)
        else:
            log.info(f"✅ Updating config {name}!")
            result = self.ce.replace_config_map(
                project_id=self.project_id, name=name, if_match="*", data=data)

        return True

    def application_info(self, name: str, details: list):
        result = self.ce.get_app(self.project_id, name)
        if info := dict(result.result):
            for detail in details:
                if detail in info.keys():
                    print(f'{detail}="{info[detail]}"')
            return True
        else:
            return False

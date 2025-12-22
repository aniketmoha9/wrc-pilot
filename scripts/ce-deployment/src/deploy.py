import argparse
import json
import sys
import logging as log
from code_engine_deployment import CodeEngineDeployment
from dotenv import dotenv_values


def parse_dict(string):
    """Parse a JSON string into a Python dictionary."""
    try:
        return json.loads(string)
    except json.JSONDecodeError:
        raise argparse.ArgumentTypeError("Must be a valid JSON string.")

# ─────────────────────────────
# Handlers with **kwargs
# ─────────────────────────────


def create_code_engine_obj(*, api_key, project_id, registry_host, registry_namespace, registry_resource_group, cloud_account_id, **_):
    return CodeEngineDeployment(
        api_key=api_key,
        project_id=project_id,
        registry_host=registry_host,
        registry_namespace=registry_namespace,
        registry_resource_group=registry_resource_group,
        cloud_acc_id=cloud_account_id
    )


def handle_build_image(*, ce: CodeEngineDeployment, path, name, tag, build_args, **_):
    if not ce.build_image(path, name, tag, build_args):
        return False
    return True


def handle_push_image(*, ce: CodeEngineDeployment, name, tag, **_):
    ce.push_image(name, tag)
    return True


def handle_create_config(
        *, ce: CodeEngineDeployment, name: str, data: dict, env_file: str, **_):
    ce.create_config(name, data, env_file)
    return True


def handle_application_deploy(
    *,
    ce: CodeEngineDeployment,
    application_name,
    image_name,
    tag,
    config_name,
    cpu,
    memory,
    min_scale,
    max_scale,
    port,
    **_
):
    ce.deploy_image(image_name, tag, application_name, cpu, memory,
                    min_scale, max_scale, port, config_name)
    return True


def handle_application_info(
    *,
    ce: CodeEngineDeployment,
    application_name: str,
    details: list,
    **_
):
    ce.application_info(application_name, details)
    return True
# ─────────────────────────────
# Command dispatcher
# ─────────────────────────────


COMMAND_HANDLERS = {
    "image-build": handle_build_image,
    "image-push": handle_push_image,
    "application-config-create": handle_create_config,
    "application-deploy": handle_application_deploy,
    "application-info": handle_application_info,
}


def dispatch_command(args):
    args_dict = vars(args)
    command = args_dict.pop("command")
    handler = COMMAND_HANDLERS.get(command)

    if handler is None:
        print(f"Unknown command: {command}", file=sys.stderr)
        sys.exit(1)

    ce = create_code_engine_obj(**args_dict)
    result = handler(ce=ce, **args_dict)

    if not result:
        sys.exit(1)
    sys.exit(0)


# ─────────────────────────────
# Argument parser setup
# ─────────────────────────────

def get_common_args():
    # 🌐 Common global arguments
    parent = argparse.ArgumentParser(add_help=False)
    parent.add_argument("--api-key", required=True, type=str,
                        help="API key for authentication")
    parent.add_argument("--project-id", required=True,
                        type=str, help="Project ID")
    parent.add_argument("--cloud-account-id", required=True,
                        type=str, help="Cloud account ID")
    parent.add_argument("--registry-namespace", required=True,
                        type=str, help="Registry namespace")
    parent.add_argument("--registry-host", required=True,
                        type=str, help="Registry host")
    parent.add_argument("--registry-resource-group",
                        type=str, help="Registry host")
    return parent


def main():
    common_args = get_common_args()
    parser = argparse.ArgumentParser(
        description="Tool to build, push, and deploy container images and applications",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    # === build image ===
    build_image = subparsers.add_parser(
        "image-build", help="Build a container image", parents=[common_args])
    build_image.add_argument("--path", required=True,
                             type=str, help="Path to the build context")
    build_image.add_argument("--name", required=True,
                             type=str, help="Image name")
    build_image.add_argument("--tag", required=True,
                             type=str, help="Image tag")
    build_image.add_argument("--build-args", type=parse_dict,
                             default={}, help="Build arguments as JSON string")

    # === create config ===
    create_config = subparsers.add_parser(
        "application-config-create", help="Build a container image", parents=[common_args])
    create_config.add_argument("--name", required=True,
                               type=str, help="Config name")
    create_config.add_argument("--data", type=parse_dict,
                               default={}, help="Config JSON Key:Value pairs.")
    create_config.add_argument("--env-file", type=str,
                               default="", help="Path to an ENV file")

    # === push image ===
    push_image = subparsers.add_parser(
        "image-push", help="Push Image", parents=[common_args])
    push_image.add_argument("--name", required=True,
                            type=str, help="Image name")
    push_image.add_argument("--tag", required=True, type=str, help="Image tag")

    # === deploy application ===
    deploy_app = subparsers.add_parser(
        "application-deploy", help="Deploy operations", parents=[common_args])

    deploy_app.add_argument(
        "--application-name", required=True, type=str, help="Name of the application")
    deploy_app.add_argument("--tag", required=True,
                            type=str, help="Image tag")
    deploy_app.add_argument("--image-name", required=True,
                            type=str, help="Name of the container image")
    deploy_app.add_argument("--config-name",
                            type=str, help="Configuration name")
    deploy_app.add_argument(
        "--cpu", type=str, default="0.5", help="CPU resources")
    deploy_app.add_argument("--memory", type=str,
                            default="1Gi", help="Memory resources")
    deploy_app.add_argument("--min-scale", type=int,
                            default=1, help="Minimum number of instances")
    deploy_app.add_argument("--max-scale", type=int,
                            default=1, help="Maximum number of instances")
    deploy_app.add_argument(
        "--port", type=int, default=8000, help="Application port")

    # === get application info ===
    info_app = subparsers.add_parser(
        "application-info", help="Gather application info", parents=[common_args])
    info_app.add_argument(
        "--application-name", required=True, type=str, help="Name of the application")
    info_app.add_argument("--details", nargs='*', help="Get details script")

    args = parser.parse_args()
    dispatch_command(args)


if __name__ == "__main__":
    main()

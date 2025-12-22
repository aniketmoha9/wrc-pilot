### Import Tools to wxO via ADK

To import orchestrate tools, **switch to the `wxo-adk` directory**

- Create venv and then install dependencies
```bash
python3.11 -m venv venv
source venv/bin/activate
pip install -r tools/requirements.txt
```

- Create environment using SaaS
```bash
orchestrate env add -n wrc-wxo -u <watsonx_orchestrate_instance_url> --type ibm_iam
```

- Activate orchestrate environment
```bash
orchestrate env activate wrc-wxo --api-key <api_key>
```

- To list your environments
```
orchestrate env list
```

- Run the following to import orchestrate connections
```bash
orchestrate connections import -f connections/milvus.yaml
orchestrate connections import -f connections/watsonxai.yaml
```

- Set connection variables
```bash
orchestrate connections set-credentials -a milvus --env live -e MILVUS_HOST=<host> -e MILVUS_PORT=<port> -e MILVUS_USER=<user> -e MILVUS_PASSWORD=<password> -e MILVUS_COLLECTION_NAME=<collection_name>
```
```bash
orchestrate connections set-credentials -a watsonxai --env live -e WATSONX_URL=<watsonx_url> -e WATSONX_API_KEY=<apikey> -e WATSONX_PROJECT_ID=<project_id>
```

- Run the following to import invdividual tools
```bash
orchestrate tools import -k python -f tools/glossary_search.py -r tools/requirements.txt -a <app_id_1> -a <app_id_2>
```
```bash
orchestrate tools import -k python -f tools/web_search.py -r tools/requirements.txt
```

<br>

### Run unit test for wxO Tool

Make sure you have required credentials setup in file `.env.test`. Then execute the command
```bash
pytest -v -s tests/test_glossary_search.py
```
```bash
pytest -v -s tests/test_web_search.py
```
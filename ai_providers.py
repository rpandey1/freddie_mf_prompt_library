from typing import Dict
class LocalProvider:
    def generate_template(self, brief: str) -> Dict[str, str]:
        body = (
            "You are a helpful assistant for Freddie Mac Multifamily.\n"
            "Task: {{ task }}\nContext: {{ context }}\nData Inputs: {{ data_inputs }}\n"
            "Constraints: {{ constraints }}\nOutput Format: {{ output_format }}\n"
        )
        schema = {"type":"object","properties":{
            "task":{"type":"string"}, "context":{"type":"string"}, "data_inputs":{"type":"string"},
            "constraints":{"type":"string"}, "output_format":{"type":"string"}}}
        return {"title": f"Generated Template — {brief[:40]}", "body": body, "variables_schema": schema}

def get_provider(config):  # simple provider switch
    return LocalProvider()

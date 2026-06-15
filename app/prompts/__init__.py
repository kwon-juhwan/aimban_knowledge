from importlib import import_module

PROMPT_MODULES = {
    "detail_page": "app.prompts.detail_page",
    "product_name": "app.prompts.product_name",
    "ad_copy": "app.prompts.ad_copy",
    "sns_content": "app.prompts.sns_content",
    "voc_analysis": "app.prompts.voc_analysis",
}

def get_prompt_module(tool_type: str):
    return import_module(PROMPT_MODULES[tool_type])

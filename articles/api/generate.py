import json
import re
import sys
import traceback
from http import HTTPStatus

from django.http import JsonResponse

from articles.services import llm
from articles.models import GptContentLog


def use_gpt(request):
    data = json.loads(request.body)

    is_applied = data['isApplied']
    log_id= data['contentLogId']
    templates = [data['prompt_for_headline'], data['prompt_for_body']]
    variables = data['variables']
    result = []
    error = None
    log = None

    if is_applied:
        try:
            log = GptContentLog.objects.get(
                block_id=data['blockId'],
                page_id=data['pageId'],
                is_applied=True,
            )
        except Exception as e:
            return JsonResponse({
                'result': [] ,
                'logId': None,
                'isApplied': False,
            })

    if log_id:
        try:
            log = GptContentLog.objects.get(pk=log_id)
        except Exception as e:
            pass

    if log:
        return JsonResponse({
            'result': json.loads(log.result_json) ,
            'variables': json.loads(log.variables_json) ,
            'logId': log.id,
            'isApplied': log.is_applied,
        })


    if not isinstance(variables, list) or not all(map(lambda item: item[1], variables)):
        response = JsonResponse({'result': [], 'error': 'Template variables must not empty'})
        response.status_code = HTTPStatus.BAD_REQUEST
        return response

    if not data.get('prompt_for_body') or not data.get('prompt_for_body'):
        response = JsonResponse({'result': [], 'error': 'Prompts must not empty'})
        response.status_code = HTTPStatus.BAD_REQUEST
        return response

    try:
        prompts = llm.compile_prompts(templates, variables)
        result = llm.use_gpt_to_generate_articles(prompts)
        is_finished = True

    except Exception as e:
        tb = sys.exc_info()[2]
        e.with_traceback(tb)
        error = e
        result = []
        is_finished = False

    log = log_gpt_content(
        templates,
        variables,
        result,
        is_finished,
        data,
        error,
    );

    response = JsonResponse({'result': result , 'logId': log.id, 'isApplied': log.is_applied })
    response.status_code = HTTPStatus.OK if not error else HTTPStatus.INTERNAL_SERVER_ERROR

    return response


def log_gpt_content(templates, variables, result, is_finished, data, error=None):
    gpt_content_log = GptContentLog(
        block_id=data['blockId'],
        page_id=data['pageId'],
        template_id=data['templateId'],
        prompts_json=json.dumps(templates),
        variables_json=json.dumps(variables),
        result_json=json.dumps(result),
        is_finished=is_finished,
        error=error_message(error),
    )
    gpt_content_log.save()

    return gpt_content_log


def error_message(error):
    if not error:
        return ""
    return f"Error: ${error}. ${traceback.extract_tb(error.__traceback__)}"


def apply_generated_content_log(request):
    data = json.loads(request.body)

    GptContentLog.objects.filter(
        block_id=data['blockId'],
        page_id=data['pageId'],
    ).update(is_applied=False)

    GptContentLog.objects.filter(
        id=data['contentLogId'],
        block_id=data['blockId'],
        page_id=data['pageId'],
    ).update(is_applied=True)

    return JsonResponse({'ok': True })

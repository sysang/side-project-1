import os
import re

import openai

from dotenv import load_dotenv
from bs4 import BeautifulSoup


load_dotenv()
openai.api_key = os.environ.get('OPENAI_KEY')
OPENAI_MODEL = 'gpt-3.5-turbo'
completion = openai.ChatCompletion()


def use_gpt_to_generate_articles(prompts):
    answers = converse_with_gpt(prompts)
    headlines = compile_headlines(answers)
    articles = compile_articles(answers)

    index_range = len(headlines) if len(headlines) < len(articles) else len(articles)
    for idx in range(index_range):
        if articles[idx]['headline']:
            continue
        articles[idx]['headline'] = headlines[idx]

    return articles


def ask_gpt(question, chat_log=None):
    if chat_log is None:
        chat_log = [{
            'role': 'system',
            'content': 'You are a helpful, upbeat and funny assistant.',
        }]
    chat_log.append({'role': 'user', 'content': question})

    response = completion.create(model=OPENAI_MODEL, messages=chat_log)
    answer = response.choices[0]['message']['content']
    chat_log.append({'role': 'assistant', 'content': answer})

    print('[DEBUG] answer: ', answer) 
    return answer, chat_log


def converse_with_gpt(prompts):
    is_end = False
    log = None
    answers = []

    if(len(prompts) == 0):
        return answers

    prompt_to_continue = 'ga alsjeblieft door met je werk of print gewoon <end/>'

    for prompt in prompts:
        answer, log = ask_gpt(prompt, log)
        answers.append(answer)
        is_end = check_if_generating_completed(answer)

    counter = 1
    while not is_end and counter <= 5:
        print('[DEBUG] continue -> is_end: ', is_end) 
        print('[DEBUG] continue -> counter: ', counter) 
        answer, log = ask_gpt(prompt_to_continue, log)
        answers.append(answer)
        is_end = check_if_generating_completed(answer)
        counter = counter + 1
        print('[DEBUG] continue -> answer:', answer) 

    return answers


def check_if_generating_completed(answer: str):
    end_pattern = re.compile(r'<end/>', re.MULTILINE)
    return bool(end_pattern.search(answer))


def compile_prompts(templates, variables):
    prompts = []
    for template in templates:
        prompt = template
        for variable in variables:
            prompt = prompt.replace(variable[0], variable[1]);
        prompts.append(prompt)

    prompt_to_format_answer = """\nHet is erg belangrijk om het begin en \
einde van elk artikel te markeren. Voeg <article> toe voor elk artikel en \
voeg </article> toe na elk artikel. Laat me ook weten wanneer je klaar bent \
met het genereren van alle benodigde artikelen door <end/> af te drukken
"""
    prompts[-1] = prompts[-1] + prompt_to_format_answer 

    return prompts


def compile_headlines(answers):
    headline_answer = answers[0]
    headline_pattern = re.compile(r'\d+(?:\.|\))?\s(.+)')
    return headline_pattern.findall(headline_answer)


def compile_articles(answers):
    if isinstance([], list):
        result = ' '.join(answers)
    else:
        result = answer

    article_pattern = re.compile(r'<article>(.+?)</article>', re.DOTALL)
    matched = article_pattern.findall(result)

    headline_pattern = re.compile(r'<h\d>(.+?)</h\d>', re.DOTALL)
    heading_pattern = re.compile(r'<h\d>.+?</h\d>', re.DOTALL)

    articles = []
    for m in matched:
        headlines = headline_pattern.findall(m)
        content_without_heading = heading_pattern.sub('', m)
        content_without_heading = f'<div>{content_without_heading}</div>'
        soup = BeautifulSoup(content_without_heading, features='lxml')
        article = {
            'headline': headlines[0] if len(headlines) > 0 else None,
            'body': soup.get_text(),
        }
        articles.append(article)

    return articles

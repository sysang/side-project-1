FROM python:3.8.13-buster

WORKDIR /usr/src/app

RUN apt-get update && apt-get upgrade -y && apt-get install lsb-release -y

RUN mkdir -p /var/backups
RUN curl https://www.postgresql.org/media/keys/ACCC4CF8.asc | apt-key add -
RUN touch /etc/apt/sources.list.d/pgdg.list && sh -c 'echo "deb http://apt.postgresql.org/pub/repos/apt $(lsb_release -cs)-pgdg main" > /etc/apt/sources.list.d/pgdg.list'
RUN apt-get update && apt-get install postgresql-client-13 -y && rm -rf /var/lib/apt/lists/*

COPY requirements.txt ./
RUN pip install --no-cache-dir torch==1.7.1+cpu -f https://download.pytorch.org/whl/torch_stable.html
RUN pip install --no-cache-dir git+https://github.com/openai/CLIP.git
RUN pip install --no-cache-dir -r requirements.txt

RUN python -m spacy download nl_core_news_lg
# Fix issue Spacy does not yet support Dutch
COPY keywords_extraction/syntax_iterators.py /usr/local/lib/python3.7/site-packages/spacy/lang/nl/
COPY etc/spacy/lang_nl__init__.py /usr/local/lib/python3.7/site-packages/spacy/lang/nl/__init__.py

COPY keywords_extraction/default_model_name.py ./
COPY keywords_extraction/download_bert_pretrained_model.py ./
RUN python download_bert_pretrained_model.py

COPY docker/app/startapp.sh /run/
CMD [ "bash", "/run/startapp.sh" ]

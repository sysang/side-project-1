import math
from typing import List
from pydantic import validate_arguments

import yake
import re
import spacy
import pytextrank

from transformers import pipeline, MBartForConditionalGeneration, MBartTokenizer, MBart50TokenizerFast

from .keysbert import KeySBERT
from .utils import PREPOSITIONS_ARTICLES
from .default_model_name import DEFAULT_EN_SUMMARIZATION_MODEL_NAME, DEFAULT_NL_SUMMARIZATION_MODEL_NAME
from .default_model_name import EN_SPACY_MODEL, NL_SPACY_MODEL
from .default_model_name import TRANSLATION_MODEL_NAME

class Algorithms():
    __instance = None

    @staticmethod
    def getInstance(language):
        if Algorithms.__instance is None:
            Algorithms(language)
        return Algorithms.__instance

    def __init__(self, language):

        if Algorithms.__instance is not None:
          raise Exception("This class is a singleton!")

        self.language = language

        self.nlp = self.get_spacy()
        self.nlp.add_pipe("textrank", last=True)

        # sbert model is multi-language
        self.sbert_model = KeySBERT(nlp=self.nlp)

        self.transformers_summarizer = self.get_summarizer()

        # translation model is multi-language
        # https://huggingface.co/docs/transformers/master/model_doc/mbart
        self.translation_model = MBartForConditionalGeneration.from_pretrained("facebook/mbart-large-50-many-to-many-mmt")
        self.translation_tokenizer = MBart50TokenizerFast.from_pretrained("facebook/mbart-large-50-many-to-many-mmt")

        Algorithms.__instance = self

    def get_summarizer(self):
      if 'nl' == self.language:
        undisputed_best_model = MBartForConditionalGeneration.from_pretrained(DEFAULT_NL_SUMMARIZATION_MODEL_NAME)
        tokenizer = MBartTokenizer.from_pretrained("facebook/mbart-large-cc25")
        summarization_pipeline = pipeline(task="summarization", model=undisputed_best_model, tokenizer=tokenizer)
        summarization_pipeline.model.config.decoder_start_token_id = tokenizer.lang_code_to_id["nl_XX" ]

        return summarization_pipeline
      else:
        return pipeline(task="summarization", model=DEFAULT_EN_SUMMARIZATION_MODEL_NAME)

    def get_spacy(self):
        if 'nl' == self.language:
            return spacy.load(NL_SPACY_MODEL)
        else:
            self.transformers_summarizer = pipeline("summarization")
            return spacy.load(EN_SPACY_MODEL)

    def yake_impl(self, text, top_n=5):
        max_ngram_size = 2
        deduplication_thresold = 0.9
        deduplication_algo = 'seqm'
        windowSize = 1
        numOfKeywords = top_n

        custom_kw_extractor = yake.KeywordExtractor(
                lan=self.language,
                n=max_ngram_size,
                dedupLim=deduplication_thresold,
                dedupFunc=deduplication_algo,
                windowsSize=windowSize,
                top=numOfKeywords,
                features=None)
        keywords = custom_kw_extractor.extract_keywords(text)

        return list(reversed(keywords))

    def keybert_impl(self, text, top_n=20):
        # languages = {'en': 'english', 'nl': 'dutch'}
        # lang = languages[language]

        keywords = self.sbert_model.extract_keyphrases(text, top_n)

        return keywords

    def textrank_impl(self, text, top_n=15):
        # add PyTextRank to the spaCy pipeline
        doc = self.nlp(text)

        regex = re.compile(r'(\w|,)+\s')

        keywords = []
        for p in doc._.phrases:
            k = p.text.lower()
            keywords.append((k, p.rank))

            if len(keywords) >= top_n:
                break

        return keywords

    def spacy_nlp(self, phrase):
      return self.nlp(phrase)

    def mbart_trainslate(self, text, source_lang='en', target_lang='nl'):
      if source_lang == target_lang:
        return text

      languege_codes = {
            'en': 'en_XX',
            'nl': 'nl_XX'
          }

      encoded_en = self.translation_tokenizer(text, return_tensors='pt')
      generated_tokens = self.translation_model.generate(**encoded_en, forced_bos_token_id=self.translation_tokenizer.lang_code_to_id[languege_codes[target_lang]])
      self.translation_tokenizer.src_lang = languege_codes[source_lang]

      return self.translation_tokenizer.batch_decode(generated_tokens, skip_special_tokens=True)[0]

    @validate_arguments
    def sbert_encode(self, corpus: List[str]):
        return self.sbert_model.model.encode(corpus, convert_to_tensor=True)

    @validate_arguments
    def transformer_summarize(self, texts: str):
      length = len(texts.split())
      max_length = math.floor(length * 1.15)
      min_length = math.floor(length * 0.85)

      if 'nl' == self.language:
        return self.transformers_summarizer(texts, max_length=max_length, min_length=min_length, early_stopping=True, truncation=True, do_sample=True, num_beams=4, top_p=0.68, top_k=83)[0]["summary_text"]
      else:
        return self.transformers_summarizer(texts, max_length=max_length, min_length=min_length, early_stopping=True, truncation=True, do_sample=True)[0]["summary_text"]

    def boost_keywords(self, keywords):
      boosted = []
      for kw in keywords:
        doc = self.spacy(kw)

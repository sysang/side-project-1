from sentence_transformers import SentenceTransformer
from default_model_name import DEFAULT_BERT_MODEL_NAME

model = SentenceTransformer(DEFAULT_BERT_MODEL_NAME, device='cpu')

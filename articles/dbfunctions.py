from django.db import transaction

def split_material_to_paragraphs(material):

    from .models import Paragraph, Keyword

    yake_keywords = Paragraph.split_keywords(material.yake_keywords)
    keybert_keywords = Paragraph.split_keywords(material.keybert_keywords)
    textrank_keywords = Paragraph.split_keywords(material.textrank_keywords)
    raw_global_keywords = yake_keywords + keybert_keywords + textrank_keywords

    raw_paragraphs = material.get_paragraphs()

    with transaction.atomic():
        for raw_p in raw_paragraphs:
            p = Paragraph(
                    text=raw_p,
                    orig_material_id=material.id,
                    orig_material_file=material.title
                    )

            p.save()

            keywords = []
            for k in raw_global_keywords:
                keywords.append(Keyword(
                        text=k,
                        hashed=Keyword.hash_text(k),
                        context='global',
                        relevance_of=p
                    ))

            if p.keywords and len(p.keywords):
                raw_local_keywords = Paragraph.split_keywords(p.keywords)
                for k in raw_local_keywords:
                    keywords.append(Keyword(
                            text=k,
                            hashed=Keyword.hash_text(k),
                            context='local',
                            relevance_of=p
                        ))

            Keyword.objects.bulk_create(keywords)

        material.set_read()
        material.save()

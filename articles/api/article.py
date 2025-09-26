from django.db import transaction
from django.shortcuts import get_object_or_404

# from rest_framework.decorators import api_view, permission_classes
# from rest_framework.permissions import IsAuthenticated
from rest_framework import serializers
from rest_framework.viewsets import ModelViewSet
# from rest_framework.response import Response

from wagtail.api.v2.views import BaseAPIViewSet

from articles.models import Article, Paragraph, ArticleParagraph, Category, CustomImage
from sitepage.models import SitePage


class ParagraphSerializer(serializers.ModelSerializer):
    class Meta:
        model = Paragraph
        fields = ['id', 'text']


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'title']


class SitePageSerializer(serializers.ModelSerializer):
    class Meta:
        model = SitePage
        fields = ['id', 'title']

class CustomImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomImage
        fields = ['id', 'title', 'thumbnail_url']

class ArticleSerializer(serializers.ModelSerializer):
    title = serializers.CharField(required=True, max_length=255)
    category = CategorySerializer(many=False, read_only=True)
    category_id = serializers.IntegerField(required=False, write_only=True)
    rootpage = SitePageSerializer(many=False, read_only=True)
    rootpage_id = serializers.IntegerField(required=True, write_only=True)
    paragraph_ids = serializers.ListField(required=True, allow_empty=False, write_only=True)
    paragraphs = ParagraphSerializer(many=True, read_only=True)
    image_thumbpos = serializers.CharField(required=False, max_length=32)
    image = CustomImageSerializer(many=False, read_only=True)
    image_id = serializers.IntegerField(required=False, write_only=True)

    class Meta:
        model = Article
        fields = ('id', 'title', 'category', 'category_id', 'paragraph_ids', 'rootpage_id', 'rootpage', 'paragraphs', 'image', 'image_id', 'image_thumbpos')

    def _store_paragraphs(self, instance, paragraph_ids):
        order = 1
        for id in paragraph_ids:
            p = Paragraph(id=id)
            article_paragraph = ArticleParagraph.objects.create(
                paragraph=p,
                article=instance,
                order=order
            )
            article_paragraph.save()

            order += 1
    def _store_optionals(self, instance, validated_data):
        if 'category_id' in validated_data:
            instance.category_id = validated_data['category_id']

        if 'image_thumbpos' in validated_data:
            instance.image_thumbpos = validated_data['image_thumbpos']

        if 'image_id' in validated_data:
            instance.image_id = validated_data['image_id']



    def _remove_paragraphs(self, instance, paragraph_ids):
        content = ArticleParagraph.objects.filter(article_id__exact=instance.id)
        current_paragraphs_ids = [p.paragraph_id for p in content]
        if current_paragraphs_ids != paragraph_ids:
            content.delete()
            return True

        return False

    def create(self, validated_data):
        title = validated_data['title']
        paragraph_ids = validated_data['paragraph_ids']
        rootpage_id = validated_data['rootpage_id']
        rootpage = get_object_or_404(SitePage, id=rootpage_id)

        with transaction.atomic():
            instance = Article(title=title)

            rootpage.add_child(instance=instance)

            self._store_paragraphs(instance, paragraph_ids)

            self._store_optionals(instance, validated_data)

            instance.save()

            return instance

    def update(self, instance, validated_data):
        instance.title = validated_data['title']

        paragraph_ids = validated_data['paragraph_ids']
        rootpage_id = validated_data['rootpage_id']

        with transaction.atomic():

            self._store_optionals(instance, validated_data)

            instance.save()

            if self._remove_paragraphs(instance, paragraph_ids):
                self._store_paragraphs(instance, paragraph_ids)

            if(instance.rootpage.id != rootpage_id):
                destination = get_object_or_404(SitePage, id=rootpage_id)
                instance.move(destination, pos='last-child')

            return instance


class ArticleAPIViewSet(ModelViewSet):
    serializer_class = ArticleSerializer
    queryset = Article.objects.all()
    # permission_classes = [IsAuthenticated]


class CategoryAPIViewSet(BaseAPIViewSet):
    filter_backends = []
    body_fields = BaseAPIViewSet.body_fields + ['title']
    listing_default_fields = BaseAPIViewSet.listing_default_fields + ['title']
    meta_fields = []
    name = 'categories'
    model = Category

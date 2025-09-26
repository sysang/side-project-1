import {stringify} from 'query-string';
import { createApi, fetchBaseQuery } from '@reduxjs/toolkit/query/react'

export const keywordsApi = createApi({
  reducerPath: 'api',
  baseQuery: fetchBaseQuery({
    baseUrl: '/',
    prepareHeaders: (headers, { getState }) => {
      headers.set('Cache-Control', 'no-store, max-age=0')
      return headers
    },
  }),
  tagTypes: [],
  endpoints: (builder) => ({
    getKeywords: builder.query({
      query: () => window.API_URL.get_keywords,
      transformResponse: (response) => {
        let list = [];
        for (const item of response){
          list.push({value: item.hashed + '', label: item.text})
        }

        return list
      }
    }),
    getSitepages: builder.query({
      query: () => window.API_URL.get_sitepages,
      transformResponse: (response) => {
        let list = [];
        for (const item of response.items){
          list.push({value: item.id + '', label: item.title})
        }

        return list
      }
    }),
    getCategories: builder.query({
      query: () => window.API_URL.get_categories,
      transformResponse: (response) => {
        let list = [];
        for (const item of response.items){
          list.push({value: item.id + '', label: item.title})
        }

        return list
      }
    }),
    getImages: builder.query({
      query: () => window.API_URL.get_images + "?fields=thumbnail_url&limit=1000000",
      transformResponse: (response) => {
        let list = [];
        for (const item of response.items){
          list.push({
            src: item.thumbnail_url,
            title: item.title,
            width: 1,
            height: 1,
            id: item.id.toString(),
            tags: item.meta.tags.join(';')
          })
        }

        return list
      }
    }),
    getParagraphs: builder.query({
      query: (selectedKeywords) => {
        let baseUrl = window.API_URL.get_paragraphs;
        let params = {'kws': []}
        selectedKeywords.forEach((item) => {
          params['kws'].push(item.value)
        })
        let paramsstr = stringify(params, {arrayFormat: ''})
        let url = `${baseUrl}?${paramsstr}`

        return url
      },
      transformResponse: (response) => {
        let list = []
        for (const item of response){
          list.push({'id': item.id, 'keywords': item.keywords ? item.keywords.replaceAll('|', ' | ') : '', 'text': item.text})
        }

        return list;
      }
    }),
  }),
})

// Export hooks for usage in functional components
export const {
  useGetKeywordsQuery,
  useGetSitepagesQuery,
  useGetCategoriesQuery,
  useGetImagesQuery,
  useGetParagraphsQuery,
} = keywordsApi


import { createAsyncThunk, createSlice } from '@reduxjs/toolkit';

import update from 'immutability-helper';
import {findIndex} from 'lodash'

import {
  onSucess,
  onDone,
  csrftoken,
  notifyError,
  notifySuccess,
} from './utils'

export const IMG_POS_OPS = [
  { label: "Top", value: "top"},
  { label: "Left", value: "left"},
  { label: "Right", value: "right"},
  { label: "Bottom", value: "bottom"},
]
const initialState = {
  newArticleTitle: '',
  newArticleParagraphs: [],
  newArticleCategory: {},
  newArticleRoot: {},
  newArticleImg: {},
  newArticleImgPos: IMG_POS_OPS[0].value,
  isModalOpening: false,
};

export const fetchArticleThunk = createAsyncThunk(
  'app/fetchArticle',
  async () => {
    const url = window.API_URL.get_article;
    const data = await fetch(url).then(onSucess).then(onDone)

    return data
  }
);

function prepareBodyParameters(
  {
    newArticleParagraphs,
    newArticleTitle,
    newArticleRoot,
    newArticleCategory,
    newArticleImg,
    newArticleImgPos,
  }
){
  if(!newArticleTitle){
    notifyError('Please fill out the title field!');
    return;
  }

  if(!newArticleRoot){
    notifyError('Please choose root page!');
    return;
  }

  if(!newArticleParagraphs.length){
    notifyError('Article has no paragraph, please select at least one!');
    return;
  }

  let paragraph_ids = newArticleParagraphs.map(paragraph => paragraph.id)
  let params = {
          'title': newArticleTitle,
          'paragraph_ids': paragraph_ids,
          'rootpage_id': newArticleRoot.value
        }

  if(newArticleCategory && newArticleCategory.value){
    params.category_id = newArticleCategory.value;
  }

  if(newArticleImg && newArticleImgPos){
    params.image_thumbpos = newArticleImgPos;
    params.image_id = newArticleImg.id
  }

  return params
}


export const postArticleThunk = createAsyncThunk(
  'app/postArticleThunk',
  async (isEditing, thunkAPI) => {
    const state = thunkAPI.getState();
    const {
      newArticleParagraphs,
      newArticleTitle,
      newArticleRoot,
      newArticleCategory,
      newArticleImg,
      newArticleImgPos,
    } = state.app;

    const url = isEditing ? window.API_URL.get_article : window.API_URL.post_article;
    const method = isEditing ? 'PUT' : 'POST'
    const params = prepareBodyParameters({
      newArticleParagraphs,
      newArticleTitle,
      newArticleRoot,
      newArticleCategory,
      newArticleImg,
      newArticleImgPos,
    });

    if(!params){
      return thunkAPI.rejectWithValue(null)
    }

    const options = {
      method: method,
      headers: {
        'Content-Type': 'application/json',
        'X-CSRFToken': csrftoken
      },
      body: JSON.stringify(params)
    }

    console.log('Make API request to URL: ', url)
    console.log('Request body', options.body)

    const response = await fetch(url, options).then(onSucess).then(onDone);

    if(!isEditing){
      notifySuccess('New article has been created succesfully.')
    } else {
      notifySuccess('Changes has been saved succesfully.')
    }

    return {isEditing}
  }
);

export const appSlice = createSlice({
  name: 'app',
  initialState,
  // The `reducers` field lets us define reducers and generate associated actions
  reducers: {
    // Use the PayloadAction type to declare the contents of `action.payload`
    addParagraphToNewArticle: (state, action) => {
      const selected = action.payload;
      state.newArticleParagraphs = update(state.newArticleParagraphs, {
        $push: [selected]
      })
    },
    removeParagraphFromNewArticle: (state, action) => {
      const removed = findIndex(state.newArticleParagraphs, {'id': action.payload})
      state.newArticleParagraphs = update(state.newArticleParagraphs, {$splice: [[removed, 1]]})
    },
    sortParagraphOfNewArticle: (state, action) => {
      const {newIndex, oldIndex} = action.payload
      const draggedItem = state.newArticleParagraphs[oldIndex]
      state.newArticleParagraphs = update(state.newArticleParagraphs, {
        $splice: [
          [oldIndex, 1],
          [newIndex, 0, draggedItem]
        ]
      })
    },
    setNewArticleTitle: (state, action) => {
      state.newArticleTitle = action.payload;
    },
    setNewArticleCategory: (state, action) => {
      state.newArticleCategory = action.payload;
    },
    setNewArticleRoot: (state, action) => {
      state.newArticleRoot = action.payload;
    },
    setNewArticleImg: (state, action) => {
      state.newArticleImg = action.payload;
    },
    setNewArticleImgPos: (state, action) => {
      state.newArticleImgPos = action.payload;
    },
    toggleModal: (state) => {
      state.isModalOpening = !state.isModalOpening;
    }
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchArticleThunk.fulfilled, (state, action) => {
        const data = action.payload;
        state.newArticleTitle = data.title;
        state.newArticleParagraphs = data.paragraphs;
        state.newArticleCategory = {
          value: data.category ? data.category.id : null,
          label: data.category ? data.category.title : null
        };
        state.newArticleRoot = {
          value: data.rootpage.id,
          label: data.rootpage.title
        };
        state.newArticleImgPos = data.image_thumbpos;
        state.newArticleImg = {
          src: data.image ? data.image.thumbnail_url : null,
          id: data.image ? data.image.id : null,
          title: data.image ? data.title : null
        };
      })
    .addCase(postArticleThunk.fulfilled, (state, action) => {
      if(!action.payload.isEditing){
        Object.assign(state, initialState);
        state.isModalOpening = false;
      }
    })
  },
});

export const {
  clearParagraphs,
  addParagraphToNewArticle,
  removeParagraphFromNewArticle,
  sortParagraphOfNewArticle,
  setNewArticleTitle,
  setNewArticleRoot,
  setNewArticleCategory,
  setNewArticleImg,
  setNewArticleImgPos,
  toggleModal,
} = appSlice.actions

export default appSlice.reducer;

import React, { useState} from 'react';
import { useSelector, useDispatch } from 'react-redux';

import throttle from 'lodash.throttle';
import Fuse from 'fuse.js'

import Select from "react-select";
import Modal from 'react-modal';

import clsx from 'clsx';
import styles from './styles.css';

import {store} from './store'
import ImageList from "./ImageList.jsx";
import ParagraphList from "./ParagraphList.jsx"
import SortableList from "./SortableList.jsx"

import {
  addParagraphToNewArticle,
  removeParagraphFromNewArticle,
  sortParagraphOfNewArticle,
  setNewArticleTitle,
  setNewArticleCategory,
  setNewArticleRoot,
  setNewArticleImg,
  setNewArticleImgPos,
  toggleModal,
  fetchArticleThunk,
  postArticleThunk,
} from "./reducers"

import {
  useGetKeywordsQuery,
  useGetSitepagesQuery,
  useGetCategoriesQuery,
  useGetImagesQuery,
  useGetParagraphsQuery,
} from './api-reducers.jsx'

const modalStyles = {
  content : {
    position: 'relative',
    top: '60px',
    marginLeft: 'auto',
    marginRight: 'auto',
    width: '67%',
    height:'585px'
  },
  overlay: {
    zIndex: 1000,
    backgroundColor: 'rgba(0, 0, 0, 0.65)'
  }
};

const customSelectorStyles = {
  container: (provided) => ({
    ...provided,
    minWidth: '680px',
    maxWidth: '1050px',
    display: 'inline-block'
  }),
}

Modal.setAppElement('#root');

const searchImage = (imageOptions, imgkeyword) => {
  let filtered

  if(!imgkeyword){
    filtered = imageOptions.map((item) => Object.assign({}, item))
  } else{
    const options = {
      threshold: 0.6,
      keys: ['title', 'tags']
    }
    const fuse = new Fuse(imageOptions, options)
    const result = fuse.search(imgkeyword)
    filtered = result.map((r) => Object.assign({}, r.item))
  }

  return filtered
};


const throttlingProxy = (() => {

  let _grit = [];
  let _memoire = [];

  const throttledFunc = throttle((fn, arg) => {
    fn(arg);
    // To know when throttling is released
    // It's kind of side effect
    // Is there better way to make it purely functional?
    _memoire = arg.split('')
  }, 1500);

  const _fn = (fn, arg) => {
    let _argArr = arg.split('');
    let _diff, _appended;

    // adding after throttling
    if(arg.indexOf(_grit.join('')) == 0 && _grit.length){
      _memoire = _grit;
    }

    // handle case of removing characters
    if(_memoire.join('').indexOf(arg) == 0){
      _grit = arg.split('');
    }

    // store the value while execution of fn being throttled
    if(_argArr.length > _memoire.length){
      _diff = _argArr.length - _memoire.length;
      _appended = _argArr.splice(_memoire.length, _diff)
      _grit = _grit.concat(_appended)
    }

    throttledFunc(fn, _grit.join(''));

    console.log('arg: ', arg);
    console.log('memoire: ', _memoire);
    console.log('grit: ', _grit);
    console.log('appended: ', _appended);
    console.log('---------')
  };

  return _fn
})()

var EDITING_MODE = false
if(window.ARTICLE_ID){
  EDITING_MODE = true;
  store.dispatch(fetchArticleThunk())
}

function App() {

  const dispatch = useDispatch()

  const [isEditing, setIsEditing] = useState(EDITING_MODE)
  const [isSearchingImage, setIsSearchingImage] = useState(false)
  const [selectedKeywords, setSelectedKeywords] = useState([])
  const [imgkeyword, setImgkeyword] = useState('')
  const [imgkeywordThrottled, setImgkeywordThrottled] = useState('')

  const keywordOptions = useGetKeywordsQuery().data;
  const sitepageOptions = useGetSitepagesQuery().data;
  const imageOptions = useGetImagesQuery().data;
  const categoryOptions = useGetCategoriesQuery().data;
  const paragraphOptions = useGetParagraphsQuery(selectedKeywords, {
    skip: !selectedKeywords || !selectedKeywords.length }).data;

  const {
    newArticleTitle,
    newArticleParagraphs,
    newArticleCategory,
    newArticleRoot,
    newArticleImg,
    newArticleImgPos,
    isModalOpening,
  } = useSelector((state) => state.app)

  if(!keywordOptions || !sitepageOptions || !imageOptions || !categoryOptions){
    return (
      <span>Loading...</span>
    )
  }

  const filteredImageOptions = searchImage(imageOptions, imgkeywordThrottled)

  return (
    <div id="app-container">
      <div className={styles.topBar}>
        <label className={styles.imageSearchChkb} htmlFor="imgsearch">
          <input type="checkbox" id="imgsearch" checked={isSearchingImage} onChange={() => setIsSearchingImage(!isSearchingImage)}/>Image
        </label>
        {
          !isSearchingImage ?
          <Select
            value={selectedKeywords}
            onChange={(selected) => setSelectedKeywords(selected)}
            options={keywordOptions}
            isMulti={true}
            theme={theme => ({
              ...theme,
              colors: {
                ...theme.colors,
                primary: '#00b0b1',
              }
            })}
            styles={customSelectorStyles}
            className={styles.topBarItem}
          /> :
          <div className={styles.imgSearchField}>
            <input  type="text" placeholder="search by image title"
              value={imgkeyword} onChange={(e) => {setImgkeyword(e.target.value); throttlingProxy(setImgkeywordThrottled, e.target.value)}} />
          </div>
        }
        <button
          type="button"
          title="View article"
          className={clsx(styles.viewBtn, styles.topBarItem)}
          onClick={() => dispatch(toggleModal())} >
          <span>View & Edit</span>
        </button>
      </div>
      {
        !isSearchingImage ?
          <ParagraphList
            paragraphOptions={paragraphOptions}
            newArticleParagraphs={newArticleParagraphs}
            onClick={(selected) => dispatch(addParagraphToNewArticle(selected))}
          />
        :
          <ImageList
            list={filteredImageOptions}
            selectedImg={newArticleImg}
            posValue={newArticleImgPos}
            onPosChange={(pos) => dispatch(setNewArticleImgPos(pos))}
            onImgSelect={(selected) => dispatch(setNewArticleImg(selected))}
          />
      }
      <Modal
        parentSelector={() => document.querySelector('#root')}
        style={modalStyles}
        id="test2"
        closeTimeoutMS={150}
        contentLabel="modalB"
        isOpen={isModalOpening}
        shouldCloseOnOverlayClick={false}
      >
        <div className={styles.modalContent}>
          <div className={styles.fieldContent}>
            <input value={newArticleTitle} onChange={(e) => dispatch(setNewArticleTitle(e.target.value))} className={styles.inputField}
              placeholder="untitled..." type="text" name="title" maxLength="255" required="" id="id_title"  autoComplete="off" />
            <Select
              value={newArticleRoot}
              options={sitepageOptions}
              onChange={(selected) => dispatch(setNewArticleRoot(selected))}
              isMulti={false}
              placeholder="parent pages"
              theme={theme => ({
                ...theme,
                colors: {
                  ...theme.colors,
                  primary: '#00b0b1',
                }
              })}
              className={styles.rootSelect}
            />
            <Select
              value={newArticleCategory}
              options={categoryOptions}
              onChange={(selected) => dispatch(setNewArticleCategory(selected))}
              isMulti={false}
              placeholder="categories"
              theme={theme => ({
                ...theme,
                colors: {
                  ...theme.colors,
                  primary: '#00b0b1',
                }
              })}
              className={styles.categorySelect}
            />
          </div>
          { <SortableList
            items={newArticleParagraphs}
            onItemRemoved={(id) => dispatch(removeParagraphFromNewArticle(id))}
            onSortEnd={({newIndex, oldIndex}) => dispatch(sortParagraphOfNewArticle({newIndex, oldIndex}))} /> }
        </div>
        <div className={styles.modalBottom}>
          <button type="button" className="button button-small " onClick={() => dispatch(postArticleThunk(isEditing))} >
            <span>{!isEditing ? "Create article" : "Save changes"}</span>
          </button>
          <button onClick={() => dispatch(toggleModal())} type="button" className="button button-small button-secondary" >
            <span>Close</span>
          </button>
        </div>
        <img
          className={styles.newArticleImg}
          alt={newArticleImg.title}
          src={newArticleImg.src}
        />
      </Modal>
    </div>
  );
}

export default App;

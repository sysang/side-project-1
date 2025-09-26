import React from "react";

import {AutoSizer, List} from 'react-virtualized';
import {find} from 'lodash'

import styles from './styles.css';

const rowRenderer = (addedParagraphs, paragraphOptions, callback) =>
  ({index, key, style}) => {
    let paragraph = paragraphOptions[index]
    let keywords = paragraphOptions[index].keywords
    let text = paragraphOptions[index].text
    let added = !!find(addedParagraphs, {'id': paragraph.id})

    return (
      <div className={styles.row} key={key} style={style}>
        {
          added ?
            <div className={styles.letter}>
              <span className={styles.added} >Added</span>
            </div>
          :
              <div onClick={() => {callback(paragraph)}} className={styles.letter}>
              <svg className={styles.icon} focusable="false"><use href="#icon-plus"></use></svg>
            </div>
        }
        <div className={styles.content}>
          <div className={styles.name}>{keywords}</div>
          <div className={styles.index}>{text}</div>
        </div>
      </div>
    );
  }

const noRowsRenderer = () => {
  return <div className={styles.noRows}>No paragraphs</div>;
};

const ParagraphList = ({newArticleParagraphs, paragraphOptions, onClick}) => {

  return (
    <AutoSizer disableHeight>
      {({width}) => (
        <List
          className={styles.List}
          height={580}
          overscanRowCount={10}
          noRowsRenderer={noRowsRenderer}
          rowCount={paragraphOptions ? paragraphOptions.length : 0}
          rowHeight={165}
          rowRenderer={rowRenderer(newArticleParagraphs, paragraphOptions, (selected) => onClick(selected))}
          width={width}
          showScrollingPlaceholder={true}
        />
      )}
    </AutoSizer>
  )
};

export default ParagraphList;

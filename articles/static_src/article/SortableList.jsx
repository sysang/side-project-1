import React from 'react';

import {SortableContainer, SortableElement} from 'react-sortable-hoc';

import styles from './styles.css';

const SortableItem = SortableElement(({value, onItemRemoved}) =>
  <li className={styles.paragraph}>
    <button onClick={() => onItemRemoved(value.id)} className={styles.removeParagraph} > Remove </button>
    <p>{value.text}</p>
  </li>);

const SortableList = SortableContainer(({items, onItemRemoved}) => {
  return (
    <ul className={styles.article}>
      {items.map((value, index) => (
        <SortableItem onItemRemoved={onItemRemoved} key={`${value.id}-${index}`} index={index} value={value} />
      ))}
    </ul>
  );
});

export default SortableList;


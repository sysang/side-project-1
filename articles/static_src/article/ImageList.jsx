import React, { useState, useEffect } from "react";

import LazyLoad from './LazyLoad.jsx'

import styles from './styles.css';
import {IMG_POS_OPS} from "./reducers"

const galleryContSelector = '#gallery-container'

const Checkmark = function({ selected }){
  return (
    <div
      style={
        selected
          ? { left: "4px", top: "4px", position: "absolute", zIndex: "1" }
          : { display: "none" }
      }
    >
      <svg
        style={{ fill: "white", position: "absolute" }}
        width="24px"
        height="24px"
      >
        <circle cx="12.5" cy="12.2" r="8.292" />
      </svg>
      <svg
        style={{ fill: "#06befa", position: "absolute" }}
        width="24px"
        height="24px"
      >
        <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm-2 15l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z" />
      </svg>
    </div>
  )
}

const imgStyle = {
  transition: "transform .135s cubic-bezier(0.0,0.0,0.2,1),opacity linear .15s",
  height: "auto",
  width: "100%",
  margin: "auto",
  display: "block",
};
const selectedImgStyle = {
  transform: "rotateZ(3deg) scale3d(0.9, 0.9, 1)",
  transition: "transform .135s cubic-bezier(0.0,0.0,0.2,1),opacity linear .15s"
};
const cont = {
  backgroundColor: "#eee",
  cursor: "pointer",
  overflow: "hidden",
  position: "relative"
};

const SelectedImage = function({
  onClick,
  photo,
  isSelected,
}){
  // const [isSelected, setIsSelected] = useState(selected);
  //calculate x,y scale

  return (
      <div
        style={{display: "block", margin: "1px", padding: "5px 15px", height: "auto", width: "170px", maxHeight: "170px", ...cont }}
        className={!isSelected ? "not-selected" : ""}
      >
        <Checkmark selected={isSelected ? true : false} />
        <LazyLoad height={150} offsetVertical={10} >
          <img
            alt={photo.title}
            style={ isSelected ? { ...imgStyle, ...selectedImgStyle } : { ...imgStyle } }
            src={photo.src}
            onClick={() => onClick(photo)}
          />
        </LazyLoad>
      </div>
  );
};

const ImageList = ({list, selectedImg, posValue, onPosChange, onImgSelect}) => {
  return (
    <div >
      <div>
        {IMG_POS_OPS.map((pos) =>
          <label className={styles.imgPostionRad} htmlFor={pos.value} key={pos.value}>
            <input type="radio"
              id={pos.value}
              value={pos.value}
              checked={pos.value == posValue}
              onChange={(e) => onPosChange(e.target.value)}/>
            {pos.label}
          </label>
        )}
      </div>
      <div className={styles.galleryCont} id={galleryContSelector}>
          {
            list.map((img, index) =>
              <SelectedImage
                photo={img}
                isSelected={img.id == selectedImg.id}
                onClick={(selected) => onImgSelect(selected)}
                key={index}
              />)
          }
      </div>
    </div>
  );
};

export default ImageList

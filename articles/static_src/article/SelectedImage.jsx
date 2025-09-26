import React from "react";

import LazyLoad from 'react-lazyload';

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
  height: "125px",
  display: "block"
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
  viewport,
}){
  // const [isSelected, setIsSelected] = useState(selected);
  //calculate x,y scale

  const viewportDOM = document.querySelector(viewport)

  return (
    <div
      style={{display: "inline-block", margin: "1px", padding: "5px", height: "125px", width: "auto", ...cont }}
      className={!isSelected ? "not-selected" : ""}
    >
      <Checkmark selected={isSelected ? true : false} />
      <LazyLoad scrollContainer={viewportDOM}>
        <img
          alt={photo.title}
          style={
            isSelected ? { ...imgStyle, ...selectedImgStyle } : { ...imgStyle }
          }
          src={photo.src}
          onClick={() => onClick(photo)}
        />
      </LazyLoad>
      <style>{`.not-selected:hover{outline:2px solid #06befa}`}</style>
    </div>
  );
};

export default SelectedImage;

import Cookies from 'js-cookie'
import { Notyf } from 'notyf';


export const csrftoken = Cookies.get('csrftoken');

export const notyf = new Notyf({
  duration: 7000,
  position: {
    x: 'right',
    y: 'top',
  },
  types: [
    {
      type: 'error',
      background: '#b4191f',
      dismissible: true
    }
  ]
});

export const notifySuccess = (msg) => {
  notyf.success(msg);
}

export const notifyError = (msg) => {
  notyf.error(msg);
}

export const onSucess = response => {
  if(response.ok){
    return response.json()
  }

  return response
}

export const onDone = response => {
  if( !(response instanceof Response)){
    return response
  }

  var errorMessage = response.status_text;

  return response.text().then(text => {
    errorMessage = text
    notifyError(errorMessage)
    throw Error(errorMessage)
  })
}

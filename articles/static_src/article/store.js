import { configureStore } from '@reduxjs/toolkit';
// import { devToolsEnhancer } from 'redux-devtools-extension';

import appSlice from './reducers';
import { keywordsApi } from './api-reducers.jsx';

export const store = configureStore({
  reducer: {
    app: appSlice,
    [keywordsApi.reducerPath]: keywordsApi.reducer,
  },
  // Adding the api middleware enables caching, invalidation, polling,
  // and other useful features of `rtk-query`.
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware().concat(keywordsApi.middleware),
});

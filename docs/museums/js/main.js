import { state } from './shared_state.js';
import * as map from './map.js';
import * as data from './data.js';
import * as info from './info.js';

const globalState = state();
const museumMap = map.create(globalState);
const infoBox = info.configureInfo(globalState, data);
data.loadData(globalState);
infoBox.addTo(museumMap);

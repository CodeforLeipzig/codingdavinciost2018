import * as map from './map.js';
import { updateProgressBar } from './progress.js';

export function showMuseumLayers(state, data) {
  var clusterLayer = L.markerClusterGroup({ chunkedLoading: true, chunkProgress: updateProgressBar, maxClusterRadius: () => 25 });
  var museumLayer = L.geoJson(data, { pointToLayer: map.createMarker(state) });
  clusterLayer.addLayer(museumLayer);
  state.getMuseumMap().addLayer(clusterLayer);
  registerLayerMouseOver(state, museumLayer);
  registerLayerMouseOut(state, museumLayer);
  museumLayer.on('click', registerLayerMouseClick(state));
  state.setLastMuseumLayer(museumLayer);
  state.setLastClusterLayer(clusterLayer);
  state.getInfo().update(state);
}

function registerLayerMouseOver(state, museumLayer) {
  museumLayer.on('mouseover', function(e) {
    var coordinates = e.layer.feature.geometry.coordinates;
    var swapped_coordinates = [coordinates[1] + map.getOffset(state.getMuseumMap().getZoom()), coordinates[0]];
    var props = e.layer.feature.properties
    var layerPopup = L.popup()
      .setLatLng(swapped_coordinates)
      .setContent(props.name)
      .openOn(state.getMuseumMap());
    state.setLayerPopup(layerPopup);
    state.getInfo().update(state);
  });
}

function registerLayerMouseOut(state, museumLayer) {
  museumLayer.on('mouseout', function (e) {
    if (state.getInfo() && state.getMuseumMap()) {
      state.getMuseumMap().closePopup(state.getInfo());
      state.getInfo().update(state);
    }
  });
}

function registerLayerMouseClick(state) {
  return (e) => {
    state.getInfo().update(state);
  }
}

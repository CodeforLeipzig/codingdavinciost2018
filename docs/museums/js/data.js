import { showMuseumLayers } from './show_museum_layer.js';

export function loadData(state) {
  fetch('geojsons/museums.geojson')
    .then(response => response.json())
    .then(data => {
      showMuseumLayers(state, data);
    });
}

import * as museum from './museum.js';

export function configureInfo(state, data) {
  // control that shows state info on hover
  var info = L.control({
    position : 'topright'
  });
  info.onAdd = function (map) {
    this._div = L.DomUtil.create('div', 'info');
    this.update(state);
    return this._div;
  };
  info.update = function (id, props) {
    var htmlInner = '<div style="width: 300px;">';
    htmlInner += "<b>Museum:</b> "
    htmlInner += museum.museumSelectionBox(state);
    htmlInner += '</div>';
    this._div.innerHTML = htmlInner;
    museum.setMuseumInSelectionBox(state);
    // innerHTML was just replaced, so the select is a fresh element with no listeners yet
    document.getElementById('museumSelection').addEventListener('change', function (e) {
      museum.handleMuseumChange(document, data, state);
    });
  }
  state.setInfo(info);
  return info;
}

import * as museum from './museum.js';

export function configureInfo(state, data) {
  // control that shows state info on hover
  var info = L.control({
    position : 'topright'
  });
  info.onAdd = function (map) {
    this._div = L.DomUtil.create('div', 'info');
    // delegate on the persistent container: survives innerHTML rewrites and
    // works even though the control is not yet attached to the document here
    this._div.addEventListener('change', function (e) {
      if (e.target && e.target.id === 'museumSelection') {
        museum.handleMuseumChange(document, data, state);
      }
    });
    this.update(state);
    return this._div;
  };
  info.update = function (id, props) {
    if (!this._div) return;
    var htmlInner = '<div style="width: 300px;">';
    htmlInner += "<b>Museum:</b> "
    htmlInner += museum.museumSelectionBox(state);
    htmlInner += '</div>';
    this._div.innerHTML = htmlInner;
    museum.setMuseumInSelectionBox(state);
  }
  state.setInfo(info);
  return info;
}

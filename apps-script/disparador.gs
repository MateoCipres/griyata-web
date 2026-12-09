/**
 * Disparador de "Actualizar desde la planilla" (actualizar.yml).
 *
 * El "schedule" de GitHub se atrasa horas; este script, vinculado a la
 * planilla, le pide a GitHub que corra el workflow cada 15 minutos.
 * El schedule del workflow queda como respaldo.
 *
 * El token NO va en este archivo: se guarda una sola vez con guardarToken()
 * en Propiedades del script (clave GITHUB_TOKEN).
 *
 * Uso, una sola vez desde el editor de Apps Script:
 *   1. guardarToken     → pide el token y lo guarda.
 *   2. crearDisparador  → crea el activador cada 15 minutos.
 *   3. probar           → dispara una vez y muestra el resultado.
 */

var REPO = 'MateoCipres/griyata-web';
var WORKFLOW = 'actualizar.yml';
var RAMA = 'main';

/** Lo llama el activador cada 15 minutos. Los errores quedan en el registro, sin mails. */
function disparar() {
  try {
    var r = pedirEjecucion_();
    if (r.codigo !== 204) {
      console.error('GitHub respondió ' + r.codigo + ': ' + r.texto);
    }
  } catch (e) {
    console.error('No se pudo disparar el workflow: ' + e);
  }
}

/** Prueba manual: dispara una vez y muestra el resultado (204 = OK). */
function probar() {
  var r = pedirEjecucion_();
  console.log(r.codigo === 204
    ? 'OK (204): el workflow quedó en cola. Mirá la pestaña Actions del repo.'
    : 'Error ' + r.codigo + ': ' + r.texto);
}

/** Crea el activador cada 15 minutos (borra antes los anteriores para no duplicar). */
function crearDisparador() {
  ScriptApp.getProjectTriggers().forEach(function (t) {
    if (t.getHandlerFunction() === 'disparar') ScriptApp.deleteTrigger(t);
  });
  ScriptApp.newTrigger('disparar').timeBased().everyMinutes(15).create();
  console.log('Activador creado: disparar() cada 15 minutos.');
}

/**
 * Una sola vez: abre un cuadro en la pestaña de la planilla para pegar el
 * token y lo guarda en Propiedades del script. Volver a correrla lo reemplaza
 * (sirve cuando el token venza).
 */
function guardarToken() {
  var ui = SpreadsheetApp.getUi();
  var resp = ui.prompt('Token de GitHub',
    'Pegá el token (empieza con github_pat_). Se guarda en Propiedades del script.',
    ui.ButtonSet.OK_CANCEL);
  if (resp.getSelectedButton() !== ui.Button.OK) return;
  var token = resp.getResponseText().trim();
  if (!token) {
    ui.alert('No se guardó nada: el cuadro estaba vacío.');
    return;
  }
  PropertiesService.getScriptProperties().setProperty('GITHUB_TOKEN', token);
  ui.alert('Token guardado.');
}

function pedirEjecucion_() {
  var token = PropertiesService.getScriptProperties().getProperty('GITHUB_TOKEN');
  if (!token) throw new Error('Falta GITHUB_TOKEN en Propiedades del script (corré guardarToken).');
  var resp = UrlFetchApp.fetch(
    'https://api.github.com/repos/' + REPO + '/actions/workflows/' + WORKFLOW + '/dispatches',
    {
      method: 'post',
      contentType: 'application/json',
      headers: {
        Authorization: 'Bearer ' + token,
        Accept: 'application/vnd.github+json',
        'X-GitHub-Api-Version': '2022-11-28'
      },
      payload: JSON.stringify({ ref: RAMA }),
      muteHttpExceptions: true
    });
  return { codigo: resp.getResponseCode(), texto: resp.getContentText() };
}

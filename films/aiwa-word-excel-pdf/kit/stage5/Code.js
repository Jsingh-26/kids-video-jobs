// Weekly reports (Google Sheets + Apps Script, free).
// Adds a Reports menu to the sheet. Build Monday deck makes a PowerPoint;
// Build Word report, Build Excel file and Build PDF make the other three files,
// and Build all three makes all of them in one go.
// Claude wrote this once. Running it uses no AI and costs nothing.
/** @OnlyCurrentDoc */

// Things you may change -------------------------------------------------
const SETTINGS = {
  company: 'Quillmoor Outfitters',   // shown on the cover slide and in file names
  sheetName: 'Sales',                // the tab that holds the data
  actionsName: 'Actions',            // the tab that holds the action list
};

function onOpen() {
  SpreadsheetApp.getUi()
    .createMenu('Reports')
    .addItem('Build Monday deck', 'openDeckBuilder')
    .addItem('Build Word report', 'buildWordReport')
    .addItem('Build Excel file', 'buildExcelFile')
    .addItem('Build PDF', 'buildPdf')
    .addItem('Build all three', 'buildAllThree')
    .addToUi();
}

function openDeckBuilder() {
  const html = HtmlService.createHtmlOutputFromFile('DeckBuilder')
    .setWidth(420).setHeight(220);
  SpreadsheetApp.getUi().showModalDialog(html, 'Building your deck');
}

// The three new items share one window, FileBuilder.html, told which file to make.
function buildWordReport() { openFileBuilder_('word', 'Building your Word file'); }
function buildExcelFile() { openFileBuilder_('excel', 'Building your Excel file'); }
function buildPdf() { openFileBuilder_('pdf', 'Building your PDF'); }
function buildAllThree() { openFileBuilder_('all', 'Building your three files'); }

function openFileBuilder_(kind, title) {
  const template = HtmlService.createTemplateFromFile('FileBuilder');
  template.kind = kind;
  // The sheet is read here and handed to the window with it. (Asking for it from
  // the window fails when the browser is signed in to two Google accounts.)
  try {
    template.data = JSON.stringify(getSalesData()).replace(/</g, '\\u003c');
  } catch (err) {
    template.data = JSON.stringify({ error: err.message });
  }
  const html = template.evaluate().setWidth(420).setHeight(220);
  SpreadsheetApp.getUi().showModalDialog(html, title);
}

// Read when the window opens. Dates are sent as text, because Apps Script
// cannot pass Date objects to the browser.
function getSalesData() {
  const sheet = SpreadsheetApp.getActive().getSheetByName(SETTINGS.sheetName);
  const values = sheet.getDataRange().getValues().slice(1).filter(r => r[0]);
  const tz = SpreadsheetApp.getActive().getSpreadsheetTimeZone();
  return {
    company: SETTINGS.company,
    rows: values.map(r => ({
      week: Utilities.formatDate(new Date(r[0]), tz, 'yyyy-MM-dd'),
      region: String(r[1]),
      revenue: Number(r[2]),
      orders: Number(r[3]),
      returns: Number(r[4]),
      target: Number(r[5]),
    })),
    actions: getActions(tz),
  };
}

// The Actions tab: Action | Owner | Due | Status. Due dates go as text too.
function getActions(tz) {
  const sheet = SpreadsheetApp.getActive().getSheetByName(SETTINGS.actionsName);
  if (!sheet) return [];
  const values = sheet.getDataRange().getValues().slice(1).filter(r => r[0]);
  return values.map(r => ({
    action: String(r[0]),
    owner: String(r[1]),
    due: Utilities.formatDate(new Date(r[2]), tz, 'yyyy-MM-dd'),
    status: String(r[3]),
  }));
}

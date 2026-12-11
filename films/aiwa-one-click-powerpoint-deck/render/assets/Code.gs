/**
 * Monday Deck Builder (Google Sheets + Apps Script, free).
 * Adds a "Reports" menu to the sheet. "Build Monday deck" opens a small window
 * that turns the Sales tab into an editable PowerPoint and downloads it.
 * Claude wrote this once; running it uses no AI and costs nothing.
 * @OnlyCurrentDoc */

// Things you may change -------------------------------------------------
const SETTINGS = {
  company: 'Quillmoor Outfitters',   // shown on the cover slide
  sheetName: 'Sales',                // the tab that holds the data
};

function onOpen() {
  SpreadsheetApp.getUi()
    .createMenu('Reports')
    .addItem('Build Monday deck', 'openDeckBuilder')
    .addToUi();
}

function openDeckBuilder() {
  const html = HtmlService.createHtmlOutputFromFile('DeckBuilder')
    .setWidth(420).setHeight(220);
  SpreadsheetApp.getUi().showModalDialog(html, 'Building your deck');
}

/** Called from the window. Dates are sent as text, because Apps Script
 *  cannot pass Date objects to the browser. */
function getSalesData() {
  const sheet = SpreadsheetApp.getActive().getSheetByName(SETTINGS.sheetName);
  const values = sheet.getDataRange().getValues().slice(1).filter(r => r[0]);
  const tz = Session.getScriptTimeZone();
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
  };
}

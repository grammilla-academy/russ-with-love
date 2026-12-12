/**
 * Russ with Love — заявки с сайта.
 * Сохраняет каждую заявку строкой в таблицу SHEET_ID и отправляет письмо на школьную почту.
 * Веб-приложение: Выполнять от имени «Меня», доступ «Все».
 */
var NOTIFY_EMAIL = 'grammilla.academy@gmail.com';
var SHEET_ID = '1kw8GlFZyxtlAcfm4w3GKgDFtJNzpZDr2Q7eWw5-1EZA';   // таблица «Russ with Love — заявки с сайта»
var SHEET_NAME = 'Заявки';
var MAX_PER_HOUR = 20;          // защита от спама и лимита Gmail (100 писем в день)
var LEVELS = ['beginner', 'intermediate', 'advanced', 'unsure'];
var LEVEL_NAMES = {beginner: 'Beginner', intermediate: 'Intermediate', advanced: 'Advanced', unsure: 'Не знает уровень'};
var HEADERS = ['Дата', 'Имя', 'Email', 'Телефон', 'Уровень', 'Сообщение', 'Язык сайта', 'Страница'];

function doPost(e) {
  var p = (e && e.parameter) || {};
  // Ловушка для ботов: настоящий посетитель это поле не видит и не заполняет.
  if (p.website) return reply_(true);
  var name = clean_(p.name, 100);
  var email = clean_(p.email, 200);
  var phone = clean_(p.phone, 40);
  var level = LEVELS.indexOf(p.level) >= 0 ? p.level : 'unsure';
  var message = clean_(p.message, 3000);
  var lang = clean_(p.lang, 5);
  var page = clean_(p.page, 300);
  if (!name || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return reply_(false, 'invalid');

  var cache = CacheService.getScriptCache();
  var count = Number(cache.get('count') || 0);
  if (count >= MAX_PER_HOUR) return reply_(false, 'busy');
  cache.put('count', String(count + 1), 3600);

  var lock = LockService.getScriptLock();
  lock.waitLock(20000);
  try {
    sheet_().appendRow([new Date(), safe_(name), safe_(email), safe_(phone), LEVEL_NAMES[level], safe_(message), lang, page]);
  } finally {
    lock.releaseLock();
  }

  var body = 'Новая заявка с сайта Russ with Love\n\n' +
    'Имя: ' + name + '\n' +
    'Email: ' + email + '\n' +
    'Телефон: ' + (phone || '—') + '\n' +
    'Уровень: ' + LEVEL_NAMES[level] + '\n' +
    'Язык сайта: ' + (lang || '—') + '\n\n' +
    'Сообщение:\n' + (message || '—') + '\n\n' +
    'Ответьте на это письмо — ответ уйдёт прямо ' + email + '.\n' +
    'Все заявки: ' + SpreadsheetApp.openById(SHEET_ID).getUrl();
  MailApp.sendEmail({
    to: NOTIFY_EMAIL,
    replyTo: email,
    subject: 'Заявка с сайта: ' + name + ' (' + LEVEL_NAMES[level] + ')',
    body: body,
    name: 'Russ with Love — сайт'
  });
  return reply_(true);
}

function doGet() {
  return reply_(true, 'Russ with Love form endpoint');
}

function sheet_() {
  var ss = SpreadsheetApp.openById(SHEET_ID);
  var sh = ss.getSheetByName(SHEET_NAME) || ss.insertSheet(SHEET_NAME, 0);
  if (sh.getLastRow() === 0) {
    sh.appendRow(HEADERS);
    sh.setFrozenRows(1);
    sh.getRange(1, 1, 1, HEADERS.length).setFontWeight('bold');
  }
  return sh;
}

function clean_(value, max) {
  return String(value || '').replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, '').trim().slice(0, max);
}

// Не даём строкам, начинающимся с = + - @, превратиться в формулы таблицы.
function safe_(value) {
  return /^[=+\-@]/.test(value) ? "'" + value : value;
}

function reply_(ok, info) {
  return ContentService.createTextOutput(JSON.stringify({ok: ok, info: info || ''}))
    .setMimeType(ContentService.MimeType.JSON);
}

/** Запустите один раз из редактора: создаёт лист и просит разрешения на таблицу и почту. */
function setup() {
  sheet_();
  Logger.log('Готово. Осталось писем на сегодня: ' + MailApp.getRemainingDailyQuota());
}

// Pure CSV helpers (no Vue). Used by the inventory export.

// Characters that make spreadsheets treat a text cell as a formula.
const FORMULA_PREFIX = /^[=+\-@]/
const NUMERIC_STRING = /^[+-]?\d+(\.\d+)?$/

export function escapeCsvField(value) {
  if (value === null || value === undefined) return ''
  // Real numbers are written as-is so negatives like -5 stay numeric.
  if (typeof value === 'number') return Number.isFinite(value) ? String(value) : ''

  let text = String(value)
  // Formula-injection guard: a leading quote makes Excel/Sheets read the cell as text.
  // Plain numeric strings (e.g. "-5.00" money columns) are data, not formulas, so skip them.
  if (FORMULA_PREFIX.test(text) && !NUMERIC_STRING.test(text)) text = "'" + text
  if (/[",\r\n]/.test(text)) text = '"' + text.replace(/"/g, '""') + '"'
  return text
}

export function buildCsv(headers, rows) {
  return [headers, ...rows]
    .map(row => row.map(escapeCsvField).join(','))
    .join('\r\n')
}

export function downloadCsv(filename, csvString) {
  // The UTF-8 BOM lets Excel detect the encoding so Japanese text is not garbled.
  const blob = new Blob(['﻿', csvString], { type: 'text/csv;charset=utf-8;' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  URL.revokeObjectURL(url)
}

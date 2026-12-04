export default [{
  files: ['**/*.js', '**/*.mjs'],
  languageOptions: { ecmaVersion: 'latest', sourceType: 'module' },
  rules: { 'no-unused-vars': 'error', 'no-undef': 'error', 'eqeqeq': 'error' },
  linterOptions: { reportUnusedDisableDirectives: 'error' },
}, {
  files: ['web/app.js'],
  languageOptions: { globals: Object.fromEntries([
    'document', 'fetch', 'FormData', 'URL', 'window', 'Blob',
  ].map(name => [name, 'readonly'])) },
}];

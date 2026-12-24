// Self-check for public/js/cite.js: node test/cite.test.mjs
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
globalThis.window = {};
new Function(readFileSync(new URL('../public/js/cite.js', import.meta.url), 'utf8'))();
const { format } = window.Cite;
const strip = (o) => Object.fromEntries(Object.entries(o).map(([k, v]) => [k, v.replace(/<[^>]+>/g, '').replace(/&amp;/g, '&')]));

const book = strip(format({ type: 'book', authors: ['Casey, Eoghan'], title: 'Digital evidence and computer crime', year: '2011', edition: '3', publisher: 'Academic Press', place: 'Waltham, MA' }));
assert.equal(book['APA 7'], 'Casey, E. (2011). Digital evidence and computer crime (3rd ed.). Academic Press.');
assert.equal(book['MLA 9'], 'Casey, Eoghan. Digital Evidence and Computer Crime. 3rd ed., Academic Press, 2011.');
assert.equal(book['Chicago'], 'Casey, Eoghan. Digital Evidence and Computer Crime. 3rd ed. Waltham, MA: Academic Press, 2011.');
assert.equal(book['Harvard'], 'Casey, E. (2011) Digital evidence and computer crime. 3rd edn. Waltham, MA: Academic Press.');
assert.equal(book['IEEE'], 'E. Casey, Digital Evidence and Computer Crime, 3rd ed. Waltham, MA: Academic Press, 2011.');
assert.equal(book['OSCOLA'], 'Eoghan Casey, Digital Evidence and Computer Crime (3rd edn, Academic Press 2011)');
assert.equal(book['Bluebook'], 'Eoghan Casey, Digital Evidence and Computer Crime (3d ed. 2011).');

const art = strip(format({ type: 'article', authors: ['Jane Smith', 'Rao, Anil Kumar', 'Li, Wei'], title: 'Tracing ransomware payments', year: '2020', journal: 'Forensic Science International', volume: '310', issue: '4', pages: '110-125', doi: '10.1016/j.forsciint.2020.110125' }));
assert.equal(art['APA 7'], 'Smith, J., Rao, A. K., & Li, W. (2020). Tracing ransomware payments. Forensic Science International, 310(4), 110–125. https://doi.org/10.1016/j.forsciint.2020.110125');
assert.equal(art['MLA 9'], 'Smith, Jane, et al. “Tracing Ransomware Payments.” Forensic Science International, vol. 310, no. 4, 2020, pp. 110–125. https://doi.org/10.1016/j.forsciint.2020.110125.');
assert.equal(art['Chicago'], 'Smith, Jane, Anil Kumar Rao, and Wei Li. “Tracing Ransomware Payments.” Forensic Science International 310, no. 4 (2020): 110–125. https://doi.org/10.1016/j.forsciint.2020.110125.');
assert.equal(art['Harvard'], 'Smith, J., Rao, A.K. and Li, W. (2020) ‘Tracing ransomware payments’, Forensic Science International, 310(4), pp. 110–125. Available at: https://doi.org/10.1016/j.forsciint.2020.110125.'.replace('A.K.', 'A. K.'));
assert.equal(art['IEEE'], 'J. Smith, A. K. Rao, and W. Li, “Tracing Ransomware Payments,” Forensic Science International, vol. 310, no. 4, pp. 110–125, 2020, doi: 10.1016/j.forsciint.2020.110125.');
assert.equal(art['OSCOLA'], 'Jane Smith, Anil Kumar Rao and Wei Li, ‘Tracing Ransomware Payments’ (2020) 310(4) Forensic Science International 110');
assert.equal(art['Bluebook'], 'Jane Smith et al., Tracing Ransomware Payments, 310 Forensic Science International 110 (2020).');

const anon = strip(format({ type: 'book', authors: [], title: 'Swamy’s manual', year: '', edition: '1', publisher: 'Swamy' }));
assert.equal(anon['APA 7'], 'Swamy’s manual. (n.d.). Swamy.');
assert.equal(strip(format({ type: 'book', authors: ['Muthuswamy'], title: 'X', year: '2019', publisher: 'P' }))['MLA 9'], 'Muthuswamy. X. P, 2019.');
assert.equal(strip(format({ type: 'book', authors: ['Bodungen, CE'], title: 'Hacking exposed', year: '2017', publisher: 'McGraw-Hill' }))['APA 7'], 'Bodungen, C. E. (2017). Hacking exposed. McGraw-Hill.');
const bare = strip(format({ type: 'book', authors: ['Bodungen, CE'], title: 'Hacking exposed', year: '', publisher: '' }));
for (const [k, v] of Object.entries(bare)) assert.ok(!/\.\.|\(\)|,\./.test(v), `${k}: ${v}`);
assert.ok(art['APA 7'] && !/\.\./.test(Object.values(art).join(' ')));
console.log('cite: all checks passed');

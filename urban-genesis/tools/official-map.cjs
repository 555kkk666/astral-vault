const fs = require('node:fs');
const [official, merged, result] = process.argv.slice(2);
const lines = fs.readFileSync(official, 'utf8').split(/\r?\n/);
const obfuscated = new Map();
for (const line of lines) {
    const hit = line.match(/^(\S+) -> (\S+):$/);
    if (hit) obfuscated.set(hit[1], hit[2]);
}
const names = new Map();
const types = { boolean:'Z', byte:'B', char:'C', short:'S', int:'I', long:'J', float:'F', double:'D', void:'V' };
function desc(type) {
    if (type.endsWith('[]')) return '[' + desc(type.slice(0,-2));
    return types[type] ?? 'L' + (obfuscated.get(type) ?? type).replaceAll('.', '/') + ';';
}
let group;
for (const line of lines) {
    const owner = line.match(/^(\S+) -> (\S+):$/);
    if (owner) {
        group = new Map();
        names.set(owner[2].replaceAll('.','/'), group);
        continue;
    }
    const entry = line.match(/^    (?:\d+:\d+:)?(\S+) ([^( :]+)(?:\(([^)]*)\))?(?::[\d:]+)? -> (\S+)$/);
    if (entry && group) {
        const [,type,name,args,key] = entry;
        const descriptor = args === undefined ? '' : '(' + (args ? args.split(',').map(desc).join('') : '') + ')' + desc(type);
        group.set(key + descriptor, name);
    }
}
const converted = new Map([...obfuscated].map(([name,key]) => [key.replaceAll('.','/'), name.replaceAll('.','/')]));
const tsrg = ['tsrg2 srg official'];
let current;
for (const line of fs.readFileSync(merged,'utf8').split(/\r?\n/)) {
    if (!line || line.startsWith('tsrg2') || line.startsWith('\t\t')) continue;
    const [a,b,c] = line.trim().split(/\s+/);
    if (!line.startsWith('\t')) {
        current = names.get(a);
        if (current) tsrg.push(b + ' ' + b);
        continue;
    }
    if (!current) continue;
    const method = b.startsWith('(');
    const value = current.get(a + (method ? b : ''));
    if (!value || value.startsWith('<')) continue;
    const descriptor = method ? ' ' + b.replace(/L([^;]+);/g, (_, type) => {
        return 'L' + (converted.get(type) ?? type) + ';';
    }) : '';
    tsrg.push('\t' + (method ? c : b) + descriptor + ' ' + value);
}
fs.writeFileSync(result, tsrg.join('\n') + '\n');

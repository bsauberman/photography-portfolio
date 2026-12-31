#!/usr/bin/env node
// stand-in for macOS jsc: load() and print() as globals
const vm=require('vm'),fs=require('fs');global.print=(...a)=>process.stdout.write(a.join(' ')+'\n');global.load=f=>vm.runInThisContext(fs.readFileSync(f,'utf8'),{filename:f});
delete global.console;delete global.window;for(const f of process.argv.slice(2))load(f);

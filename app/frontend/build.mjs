import {build} from 'esbuild';
import {copyFileSync,readFileSync,writeFileSync,mkdirSync,existsSync} from 'node:fs';
mkdirSync('dist',{recursive:true})
const result = await build({entryPoints:['src/index.tsx'],bundle:true,write:false,format:'esm',minify:true,define:{'process.env.NODE_ENV':'"production"'},legalComments:'inline',target:'es2022',metafile:true});
writeFileSync('dist/ui.js',result.outputFiles[0].contents)
for (const name of ['latin','latin-ext']) copyFileSync('node_modules/@fontsource-variable/inter/files/inter-'+name+'-wght-normal.woff2','dist/'+name+'.woff2')
const pkgs=new Set(['@fontsource-variable/inter','tailwindcss'])
for(const file of Object.keys(result.metafile.inputs)) {
  const parts=file.split('node_modules/').at(-1).split('/')
  if(file.includes('node_modules/'))pkgs.add(parts.slice(0,parts[0].startsWith('@')?2:1).join('/'))
}
const notices=[]
for (const pkg of pkgs) {
  const file=['LICENSE','LICENSE.txt','LICENSE.md','LICENSE-MIT','LICENSE.MD'].map(n=>'node_modules/'+pkg+'/'+n).find(existsSync)
  if(file)notices.push(pkg+'\n'+readFileSync(file,'utf8'))
}
writeFileSync('dist/LICENSES.txt',notices.join('\n\n'))

/**
 * Render two measured DNA/AGP arrays from the public Cell Painting Gallery.
 * Run "node figures/lab2_fields.mjs [cache-dir]" in the project root.
 * Requires Node 18+, curl and ImageMagick. No network is used by the web deck.
 */
import fs from 'node:fs'
import {createHash} from 'node:crypto'
import {execFileSync} from 'node:child_process'
import {gunzipSync} from 'node:zlib'
import assert from 'node:assert/strict'

const out='figures/assets/lab2'
const cache=process.argv[2] || 'cache/lab2'
for(const dir of [out,cache])fs.mkdirSync(dir,{recursive:true})
const plateRecords=gunzipSync(fs.readFileSync('metadata/plate.csv.gz')).toString().split(/\r?\n/)
const wellRecords=gunzipSync(fs.readFileSync('metadata/well.csv.gz')).toString().split(/\r?\n/)
const source='source_2', well='C04', site=1, pixels=996
const meta=fs.readFileSync('metadata/microscope_config.csv','utf8').split(/\r?\n/)
const microns=+meta.find(row=>row.startsWith(source+',')).split(',')[meta[0].split(',').indexOf('Metadata_Pixel_Size_Microns')]
assert.equal(microns,0.65)
const root='https://cellpainting-gallery.s3.amazonaws.com/cpg0016-jump/'+source
const channels=['DNA','AGP']
const fields=[], data=[]
function fetchFile(url,dest){
  if(!fs.existsSync(dest)){
    execFileSync('curl',['--fail','-sS','--retry','2','--max-time','90',url,'-o',dest+'.part'])
    fs.renameSync(dest+'.part',dest)
  }
  return fs.readFileSync(dest)
}
const im=fs.existsSync('/usr/bin/convert')?'convert':'magick'
for(const [batch,plate] of [['20210726_Batch_7','1086293386'],['20210830_Batch_11','1086290477']]){
  const number=batch.split('_').at(-1)
  assert(plateRecords.includes([source,batch,plate,'COMPOUND'].join(',')))
  assert(wellRecords.includes([source,plate,well,'JCP2022_033924'].join(',')))
  const manifest=root+'/workspace/load_data_csv/'+batch+'/'+plate+'/load_data.csv'
  const lines=fetchFile(manifest,cache+'/'+number+'.csv').toString().trim().split(/\r?\n/)
  const columns=lines.shift().split(',')
  const rows=lines.map(line=>line.split(',')).filter(r=>r[columns.indexOf('Metadata_Well')]===well&&+r[columns.indexOf('Metadata_Site')]===site)
  assert.equal(rows.length,1)
  const row=Object.fromEntries(columns.map((key,i)=>[key,rows[0][i]]))
  assert.deepEqual([row.Metadata_Source,row.Metadata_Batch,row.Metadata_Plate],[source,batch,plate])
  const records={},arrays={}
  for(const channel of channels){
    const url=row['URL_Orig'+channel].replace('s3://cellpainting-gallery/','https://cellpainting-gallery.s3.amazonaws.com/')
    assert(url.startsWith(root+'/images/'+batch+'/images/'+plate+'/'))
    const file=cache+'/'+batch+'-'+channel+'.tif'
    const tiff=fetchFile(url,file)
    const read=args=>execFileSync(im,[file,...args],{maxBuffer:8*1024*1024})
    assert.equal(read(['-format','%wx%h-%z','info:']).toString(),'996x996-16')
    const buf=read(['-depth','16','-endian','LSB','gray:-'])
    assert.equal(buf.length,pixels*pixels*2)
    const values=new Uint16Array(buf.buffer,buf.byteOffset,buf.length/2)
    const sorted=values.slice().sort()
    const q=p=>sorted[Math.round(p*(sorted.length-1))]
    arrays[channel]=values
    records[channel]={url,sha256:createHash('sha256').update(tiff).digest('hex'),min:sorted[0],median:q(.5),p998:q(.998),max:sorted.at(-1)}
  }
  fields.push({batch,plate,well,site,manifest,channels:records})
  data.push(arrays)
}
// Apply the same numerical transfer function to both fields in each channel.
// A shared arcsinh scale retains differences in the dimmer field as well as the brighter one.
const colors={DNA:[239,116,173],AGP:[63,224,160]}
const upper=Object.fromEntries(channels.map(c=>[c,Math.max(...fields.map(f=>f.channels[c].p998))]))
const scale=(x,hi)=>Math.min(1,Math.asinh(40*x/hi)/Math.asinh(40))
for(const [i,f] of fields.entries()){
  const rgb=Buffer.alloc(pixels*pixels*3)
  for(let j=0;j<pixels*pixels;j++){
    const dna=scale(data[i].DNA[j],upper.DNA), agp=scale(data[i].AGP[j],upper.AGP)
    for(let k=0;k<3;k++)
      rgb[j*3+k]=Math.round(dna*colors.DNA[k]+(1-dna)*agp*colors.AGP[k])
  }
  f.render='batch-'+f.batch.split('_').at(-1)+'.jpg'
  execFileSync(im,['-size',pixels+'x'+pixels,'-depth','8','rgb:-','-sampling-factor','4:4:4','-quality','94',out+'/'+f.render],{input:rgb})
}
const provenance={dataset:'cpg0016-jump',source,treatment:'DMSO',perturbation:'JCP2022_033924',
  metadata_commit:fs.readFileSync('metadata/COMMIT','utf8').trim().split(' ')[0],pixels,microns_per_pixel:microns,
  field_width_um:pixels*microns,colors,upper,transfer:'min(1, asinh(40 * value / upper) / asinh(40)), per channel with common bounds across batches. DNA over AGP. Full fields.',fields}
fs.writeFileSync(out+'/fields.json',JSON.stringify(provenance,null,2)+'\n')
console.log(fields.map(f=>[f.batch,...channels.map(c=>f.channels[c].p998)]))

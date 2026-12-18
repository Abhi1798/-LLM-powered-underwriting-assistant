import test from 'node:test';
import assert from 'node:assert/strict';
import {validateFile,assessmentUrl,MAX_BYTES,assess} from './api.js';
import {samples,sampleResult} from './demo.js';
test('validates extension and size',()=>{assert.equal(validateFile({name:'FORM.PDF',size:40}),'');assert.ok(validateFile({name:'form.exe',size:1}));assert.ok(validateFile({name:'form.pdf',size:MAX_BYTES+1}));assert.ok(validateFile(null))});
test('insurance type is a query parameter',()=>{assert.equal(assessmentUrl('motor'),'/assess?insurance_type=motor');assert.equal(assessmentUrl(''),'/assess')});
test('all samples have clearly marked illustrative data',()=>{for(const sample of samples){const d=sampleResult(sample.id);assert.equal(d.mode,'sample');assert.equal(d.status,'success');assert.equal(d.scoring.confidence,'Not evaluated')}});
test('request contract and error propagation',async()=>{const orig=globalThis.fetch;try{globalThis.fetch=async(url,opts)=>{assert.equal(url,'/assess?insurance_type=travel');assert.equal(opts.headers['X-Demo-Token'],'token');assert.ok(opts.body.has('file'));return {ok:true,json:async()=>({status:'success'})}};assert.equal((await assess(new File(['%PDF-'],'form.pdf'),'travel','token')).status,'success');globalThis.fetch=async()=>({ok:false,status:401,json:async()=>({detail:'Invalid token'})});await assert.rejects(assess(new File(['%PDF-'],'form.pdf'),'','bad'),/Invalid token/)}finally{globalThis.fetch=orig}});

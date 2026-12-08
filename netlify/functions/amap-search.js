'use strict';
const A=require('../lib/amap-hosted');
exports.handler=e=>A.hostedSearch(e,process.env);

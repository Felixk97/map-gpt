'use strict';
const A=require('../lib/amap-hosted');
exports.handler=e=>A.config(e,process.env);

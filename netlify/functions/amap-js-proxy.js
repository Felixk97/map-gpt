'use strict';
const A=require('../lib/amap-hosted');
exports.handler=e=>A.proxy(e,process.env);

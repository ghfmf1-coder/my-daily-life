import assert from "node:assert/strict";
import { adsRequest, customerIds, findProductionAccount, keywordInput, lookupKeywords } from "./keyword-planner.mjs";

assert.deepEqual(customerIds({resourceNames:["customers/1234567890","customers/invalid"]}),["1234567890"]);
assert.equal(keywordInput(null).error,"invalid_keywords_or_account");
const customerId="123-456-7890";
assert.equal(keywordInput({customerId,keywords:["test"],target:"XX"}).error,"invalid_target");
assert.equal(keywordInput({customerId,keywords:["test"],mode:"other"}).error,"invalid_mode");
assert.equal(keywordInput({customerId,loginCustomerId:"bad",keywords:["test"]}).error,"invalid_keywords_or_account");
for(const [target,mode,geo,language] of [["KR","ideas","2410","1012"],["US","historical","2840","1000"]]){
  const input=keywordInput({customerId,loginCustomerId:"109-876-5432",keywords:[" test ","test"],target,mode});
  const metrics={avgMonthlySearches:"0",monthlySearchVolumes:[{year:"2026",month:"OCTOBER"}],competition:"LOW",lowTopOfPageBidMicros:"0"};
  const actual=await lookupKeywords("test-token",input,async (url,options)=>{
    const body=JSON.parse(options.body);
    assert.equal(options.headers["login-customer-id"],"1098765432");
    if(url.endsWith("googleAds:search")) return Response.json({results:[{customer:{currencyCode:"USD"}}]});
    assert.ok(url.endsWith(mode==="ideas"?":generateKeywordIdeas":":generateKeywordHistoricalMetrics"));
    assert.deepEqual(body.geoTargetConstants,["geoTargetConstants/"+geo]);
    assert.equal(body.language,"languageConstants/"+language);
    assert.equal(body.keywordPlanNetwork,"GOOGLE_SEARCH");
    assert.deepEqual(body.keywordSeed?.keywords??body.keywords,["test"]);
    return Response.json({results:[{text:"test",closeVariants:["tests"],[mode==="ideas"?"keywordIdeaMetrics":"keywordMetrics"]:metrics}]});
  });
  assert.equal(actual.status,200);
  assert.equal(actual.data.target,target);
  assert.equal(actual.data.currencyCode,"USD");
  assert.deepEqual(actual.data.results,[{keyword:"test",closeVariants:["tests"],metrics}]);
}
const listed=async (url,options)=>{
  if(url.endsWith("listAccessibleCustomers"))return Response.json({resourceNames:["customers/1234567890","customers/0987654321"]});
  assert.match(JSON.parse(options.body).query,/customer.test_account/);
  const manager=url.includes("0987654321");
  return Response.json({results:[{customer:{manager,status:"ENABLED",testAccount:false}}]});
};
const production=await findProductionAccount("test-token",listed);
assert.deepEqual(production,{status:200,data:{customerId:"1234567890"}});
const rejected=await adsRequest("test-token","customers:listAccessibleCustomers",undefined,undefined,
 async()=>Response.json({error:{status:"PERMISSION_DENIED",message:"not returned",details:[{reason:"SERVICE_DISABLED",metadata:{test:"not returned"}}]}},{status:403,headers:{"request-id":"request_123"}}));
assert.deepEqual(rejected,{status:502,data:{error:"google_ads_keyword_request_failed",httpStatus:403,googleStatus:"PERMISSION_DENIED",googleCode:"SERVICE_DISABLED",requestId:"request_123"}});
console.log("Google Ads keyword input, market, metrics, manager header and error checks passed");

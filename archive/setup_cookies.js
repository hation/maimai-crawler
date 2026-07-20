const cookies = [
  { name: 'HWWAFSESTIME', value: '1783739690275', domain: '.maimai.cn' },
  { name: 'HWWAFSESID', value: '8ac1c8bcdbf917072c', domain: '.maimai.cn' },
  { name: 'AGL_USER_ID', value: 'b4553d80-00d0-462b-bcbb-e6dec3177b0d', domain: '.maimai.cn' },
  { name: 'browser_fingerprint', value: '30E63CFF', domain: '.maimai.cn' },
  { name: '_buuid', value: '7183e158-e809-4da4-acd9-75e7126cfd6a', domain: '.maimai.cn' },
  { name: 'seid', value: 's1783831236023', domain: '.maimai.cn' },
  { name: 'u', value: '168928226', domain: '.maimai.cn' },
  { name: 'access_token', value: '1.ed855b061c65fe41469f9c0c3892bd44', domain: '.maimai.cn' },
  { name: 'channel', value: 'www', domain: '.maimai.cn' },
  { name: 'maimai_version', value: '4.0.0', domain: '.maimai.cn' },
  { name: 'session', value: 'eyJzZWNyZXQiOiIxTVpGTk1Pa1RHUHN5OURCbnFfWklOUHYiLCJ1IjoiMTY4OTI4MjI2IiwiX2V4cGlyZSI6MTc4MzkxNzgwNTU1MiwiX21heEFnZSI6ODY0MDAwMDB9', domain: '.maimai.cn' },
  { name: 'csrftoken', value: 'EH9QjMeT-q19kE2_4mrBOC_8XHoSC3Zhi5l8', domain: '.maimai.cn' }
];

cookies.forEach(cookie => {
  document.cookie = `${cookie.name}=${cookie.value}; domain=${cookie.domain}; path=/`;
});

console.log('Cookies set:', document.cookie.length);

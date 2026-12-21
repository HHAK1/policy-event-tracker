// Run against the built publications page, with only the comparative widget in scope.
const fs = require('node:fs'), assert = require('node:assert/strict')
const page = fs.readFileSync(process.argv[2], 'utf8')
const source = page.slice(page.indexOf('function updateIdentification()')).split('</script>')[0]
const options = {fit:['12.30','+34.14%'], noMY:['17.27','-4.47%'],zero:['16.50','0.00%'],relax:['11.35 – 18.23','-9.49% – +45.36%']}
for (const lang of ['en','hy']) {
  const selector = {value:'fit', addEventListener(event,fn){assert.equal(event,'change');this.change=fn}}
  const nodes = {causalSpec:selector, causalKg:{}, causalGap:{}}
  const document = {getElementById:id=>nodes[id]}
  eval(source)
  for(const [key,expected] of Object.entries(options)){
    assert(page.includes('option value="'+key+'" data-hy='))
    selector.value=key
    selector.change()
    assert.deepEqual([nodes.causalKg.textContent,nodes.causalGap.textContent],
      expected.map(x=>lang==='hy'?x.replaceAll('.',','):x))
  }
  console.log(lang, '4 comparisons verified')
}


(function(){
  'use strict';
  const $=id=>document.getElementById(id);
  const parseBR=value=>{
    const s=String(value||'').trim().replace(/\s+/g,'');
    if(!s)return null;
    if(!/^(?:\d+|\d{1,3}(?:\.\d{3})+)(?:,\d{1,2})?$/.test(s))return NaN;
    const n=Number(s.replace(/\./g,'').replace(',','.'));
    return Number.isFinite(n)&&n>=0?n:NaN;
  };
  const fmtMoney=(n,c)=>new Intl.NumberFormat('pt-BR',{style:'currency',currency:c,maximumFractionDigits:2}).format(n);
  const fmtPercent=n=>new Intl.NumberFormat('pt-BR',{minimumFractionDigits:2,maximumFractionDigits:2}).format(n)+'%';
  function showCard(prefix,target){
    const sales=parseBR($(prefix+'-sales').value),spend=parseBR($(prefix+'-spend').value),attr=parseBR($(prefix+'-attributed').value);
    const result=$(prefix+'-result');
    const errors=[];
    if(sales===null||Number.isNaN(sales))errors.push('vendas totais');
    if(spend===null||Number.isNaN(spend))errors.push('gasto em Ads');
    if(Number.isNaN(attr))errors.push('vendas atribuídas (use valor positivo/zero ou deixe vazio)');
    if(errors.length){result.textContent='Corrija: '+errors.join(', ')+'. Use apenas números não negativos no formato brasileiro (ex.: 1.234,56).';return false;}
    const cur=$(prefix+'-currency').value;
    const tacos=sales===0?null:(spend/sales*100);
    const acos=attr===null||attr===0?null:(spend/attr*100);
    result.replaceChildren();
    const title=document.createElement('div');title.className='result-title';title.textContent='Resultado calculado dos valores informados';result.append(title);
    const grid=document.createElement('div');grid.className='metric-grid';
    const values=[['Vendas totais',fmtMoney(sales,cur)],['Gasto em Ads',fmtMoney(spend,cur)],['TACOS',tacos===null?'n/c · vendas zero':fmtPercent(tacos)],['ACOS',acos===null?(attr===null?'n/c · sem venda atribuída':'n/c · atribuição zero'):fmtPercent(acos)]];
    for(const [label,value] of values){const box=document.createElement('div');box.className='metric';const l=document.createElement('span');l.textContent=label;const v=document.createElement('strong');v.textContent=value;box.append(l,v);grid.append(box);}
    result.append(grid);
    const status=document.createElement('p');status.className='status';
    if(tacos===null){status.textContent='TACOS não calculável com vendas totais iguais a zero.';}
    else if(tacos<=target){status.classList.add('good');status.textContent='TACOS na meta configurada ('+fmtPercent(target)+'); isso não confirma lucro.';}
    else{status.classList.add('warn');status.textContent='TACOS acima da meta configurada ('+fmtPercent(target)+'); não é recomendação automática de ajuste.';}
    result.append(status);
    if($('period').value.trim()){const per=document.createElement('p');per.className='small';per.textContent='Período declarado: '+$('period').value.trim()+' · moeda: '+cur+'.';result.append(per);}
    return true;
  }
  function calculate(){
    const target=parseBR($('target').value);
    const fee=parseBR($('toolfee').value);
    const message=$('form-message');message.textContent='';
    if(!String($('period').value||'').trim()){message.textContent='Informe o período usado para comparar os relatórios.';$('period').focus();return;}
    if(target===null||Number.isNaN(target)||target>100){message.textContent='Informe uma meta TACOS entre 0 e 100%.';$('target').focus();return;}
    if(fee!==null&&Number.isNaN(fee)){message.textContent='A mensalidade opcional deve ser um valor não negativo em formato brasileiro.';$('toolfee').focus();return;}
    $('fee-summary').textContent=fee===null?'Assinatura da ferramenta não informada; mantenha esse custo separado.':'Assinatura da ferramenta: '+fmtMoney(fee,'USD')+'/mês (software, separado de Ads; fora de TACOS/ACOS).';
    const ok1=showCard('ml',target),ok2=showCard('amz',target);
    if(!ok1||!ok2)message.textContent='Confira os campos marcados nos dois marketplaces; os resultados não usam dados conectados.';
  }
  $('calculate').addEventListener('click',calculate);
  $('example').addEventListener('click',()=>{
    $('period').value='Exemplo fictício · mesmo período';$('target').value='7,5';$('toolfee').value='29,00';
    $('ml-currency').value='BRL';$('ml-sales').value='18.000,00';$('ml-spend').value='1.350,00';$('ml-attributed').value='9.000,00';
    $('amz-currency').value='BRL';$('amz-sales').value='12.000,00';$('amz-spend').value='1.000,00';$('amz-attributed').value='6.000,00';
    calculate();$('form-message').textContent='Exemplo fictício carregado: Mercado Livre TACOS 7,50%; Amazon TACOS 8,33%. Nenhum desses números veio de uma conta.';
  });
  $('reset').addEventListener('click',()=>{
    ['period','toolfee','ml-sales','ml-spend','ml-attributed','amz-sales','amz-spend','amz-attributed'].forEach(id=>$(id).value='');
    $('target').value='7,5';$('ml-currency').value='BRL';$('amz-currency').value='BRL';$('fee-summary').textContent='Assinatura da ferramenta não informada; mantenha esse custo separado.';$('form-message').textContent='Campos limpos.';
    for(const id of ['ml-result','amz-result']){$(id).replaceChildren();const title=document.createElement('div');title.className='result-title';title.textContent='Resultado dos valores digitados';const p=document.createElement('p');p.className='small';p.textContent='Preencha vendas e gasto e toque em calcular.';$(id).append(title,p);}
  });
  document.querySelectorAll('input').forEach(input=>input.addEventListener('input',()=>{if($('form-message').textContent.startsWith('Exemplo fictício'))$('form-message').textContent='';}));
})();


const custoTela           = document.getElementById('custoTela');
const custoBateria        = document.getElementById('custoBateria');
const custoConectorC      = document.getElementById('custoConectorC');
const custoConectorV8     = document.getElementById('custoConectorV8');
const custoConectorIphone = document.getElementById('custoConectorIphone');
const telaAvista          = document.getElementById('telaAvista');
const telaPrazo           = document.getElementById('telaPrazo');
const precoBateria        = document.getElementById('precoBateria');
const precoConectorC      = document.getElementById('precoConectorC');
const precoConectorV8     = document.getElementById('precoConectorV8');
const precoConectorIphone = document.getElementById('precoConectorIphone');
const valorTotal          = document.getElementById('valorTotal');

function fmt(v) {
  return 'R$ ' + v.toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

function calcular() {
  const tela        = parseFloat(custoTela.value)           || 0;
  const bateria     = parseFloat(custoBateria.value)        || 0;
  const conectorC   = parseFloat(custoConectorC.value)      || 0;
  const conectorV8  = parseFloat(custoConectorV8.value)     || 0;
  const conectorIph = parseFloat(custoConectorIphone.value) || 0;

  const vendaTelaAvista  = tela        * 2.68;
  const vendaTelaPrazo   = tela        * 2.80;
  const vendaBateria     = bateria     * 2.90;
  const vendaConectorC   = conectorC   * 3.714;
  const vendaConectorV8  = conectorV8  * 3.145;
  const vendaConectorIph = conectorIph * 5.50;

  telaAvista.textContent          = fmt(vendaTelaAvista);
  telaPrazo.textContent           = fmt(vendaTelaPrazo);
  precoBateria.textContent        = fmt(vendaBateria);
  precoConectorC.textContent      = fmt(vendaConectorC);
  precoConectorV8.textContent     = fmt(vendaConectorV8);
  precoConectorIphone.textContent = fmt(vendaConectorIph);

  const total = vendaTelaAvista + vendaBateria + vendaConectorC + vendaConectorV8 + vendaConectorIph;
  valorTotal.textContent = fmt(total);
}

function calcularEntrega() {
  const horarioVal = document.getElementById('horarioEntrada').value;
  const dataVal    = document.getElementById('dataOrcamento').value;
  const box        = document.getElementById('previsaoEntrega');

  if (horarioVal.length < 5) { box.style.display = 'none'; return; }

  const [hh, mm] = horarioVal.split(':').map(Number);
  if (isNaN(hh) || isNaN(mm)) { box.style.display = 'none'; return; }

  const totalMin = hh * 60 + mm;
  const t0800 = 8  * 60;
  const t0930 = 9  * 60 + 30;
  const t1400 = 14 * 60;

  box.style.display = 'block';
  box.className = 'entrega-box';

  if (totalMin >= t0800 && totalMin <= t0930) {
    box.classList.add('ok');
    box.innerHTML = '✅ Previsão de entrega: <strong>hoje às 15:20</strong>';
  } else if (totalMin > t0930 && totalMin <= t1400) {
    box.classList.add('ok');
    box.innerHTML = '✅ Previsão de entrega: <strong>hoje às 19:00</strong>';
  } else if (totalMin > t1400) {
    box.classList.add('proximo');
    let dataEntrega = '';
    if (dataVal.length === 10) {
      const [d, m, a] = dataVal.split('/').map(Number);
      const dt = new Date(a, m - 1, d);
      dt.setDate(dt.getDate() + 1);
      const dd  = String(dt.getDate()).padStart(2, '0');
      const mm2 = String(dt.getMonth() + 1).padStart(2, '0');
      const aa  = dt.getFullYear();
      dataEntrega = ` — ${dd}/${mm2}/${aa}`;
    }
    box.innerHTML = '🗓️ Entrega no próximo dia' + dataEntrega + ' às <strong>15:20</strong>';
  } else {
    box.style.display = 'none';
  }
}

document.getElementById('dataOrcamento').addEventListener('input', function(e) {
  let v = e.target.value.replace(/\D/g, '').slice(0, 8);
  if (v.length >= 5) v = v.slice(0,2) + '/' + v.slice(2,4) + '/' + v.slice(4);
  else if (v.length >= 3) v = v.slice(0,2) + '/' + v.slice(2);
  e.target.value = v;
  calcularEntrega();
});

document.getElementById('horarioEntrada').addEventListener('input', function(e) {
  let v = e.target.value.replace(/\D/g, '').slice(0, 4);
  if (v.length >= 3) v = v.slice(0,2) + ':' + v.slice(2);
  e.target.value = v;
  calcularEntrega();
});

custoTela.addEventListener('input', calcular);
custoBateria.addEventListener('input', calcular);
custoConectorC.addEventListener('input', calcular);
custoConectorV8.addEventListener('input', calcular);
custoConectorIphone.addEventListener('input', calcular);
calcular();
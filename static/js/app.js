const $ = (id) => document.getElementById(id);
const charts = {};
let activeView = "overview";
let currentPage = 1;
let currentPages = 1;
let searchTimer = null;

const colors = ["#ff6848","#54c5d7","#e5b86c","#8b8df4","#74d6a0","#d48cbb","#9ba8b0"];
const moneyCr = n => "₹" + (Number(n || 0) / 10000000).toFixed(2) + " Cr";
const moneyShort = n => {
  n = Number(n || 0);
  if (Math.abs(n) >= 10000000) return "₹" + (n/10000000).toFixed(2) + " Cr";
  if (Math.abs(n) >= 100000) return "₹" + (n/100000).toFixed(2) + " L";
  return "₹" + n.toLocaleString("en-IN",{maximumFractionDigits:0});
};
const number = n => Number(n || 0).toLocaleString("en-IN",{maximumFractionDigits:0});
const pct = n => Number(n || 0).toFixed(2) + "%";

function filterParams() {
  const params = new URLSearchParams();
  const map = {vehicle_type:"filterVehicle", service_type:"filterService", status:"filterStatus", payment_mode:"filterPayment"};
  Object.entries(map).forEach(([key,id]) => { if ($(id).value) params.set(key,$(id).value); });
  return params;
}
async function getJSON(url) {
  const res = await fetch(url);
  if (!res.ok) throw new Error("Server request failed");
  return res.json();
}
function showToast(message, error=false) {
  const el = $("toast"); el.textContent = message;
  el.style.borderColor = error ? "#8e493c" : "#426354";
  el.style.color = error ? "#ffd2c6" : "#c9f2d9";
  el.classList.add("show"); setTimeout(()=>el.classList.remove("show"),3400);
}
function makeChart(id, type, labels, values, opts={}) {
  const canvas = $(id); if (!canvas) return;
  if (charts[id]) charts[id].destroy();
  const isMoney = opts.money || false;
  const isDonut = ["doughnut","polarArea"].includes(type);
  charts[id] = new Chart(canvas, {
    type,
    data: {labels, datasets:[{
      label: opts.label || "Records", data: values,
      backgroundColor: isDonut ? colors : (opts.horizontal ? colors.slice(0,values.length) : (type==="line" ? "rgba(255,104,72,.14)" : colors[0])),
      borderColor: type==="line" ? "#ff795d" : (isDonut ? "#171c21" : colors[0]),
      borderWidth: type==="line" ? 2.5 : (isDonut ? 2 : 0),
      borderRadius: type==="bar" ? 5 : 0,
      fill: type==="line",
      tension: .34,
      pointRadius: type==="line" ? 2.5 : 0,
      pointBackgroundColor:"#ff987d",
      hoverOffset: isDonut ? 8 : 0,
      barThickness: opts.barThickness || "flex"
    }]},
    options: {
      responsive:true, maintainAspectRatio:false,
      indexAxis: opts.horizontal ? "y" : "x",
      plugins:{legend:{display:isDonut,position:"bottom",labels:{color:"#aeb9be",usePointStyle:true,boxWidth:8,padding:16,font:{family:"Manrope",size:9}}},tooltip:{backgroundColor:"#0d1115",borderColor:"#45515a",borderWidth:1,titleColor:"#fff",bodyColor:"#cbd3d6",padding:10,callbacks:{label:(ctx)=>`${ctx.dataset.label}: ${isMoney ? moneyShort(ctx.raw) : number(ctx.raw)}`}}},
      scales: isDonut ? {} : {
        x:{grid:{color:"rgba(150,165,175,.10)"},ticks:{color:"#829097",font:{size:9},callback: function(v) {return opts.horizontal ? (isMoney ? moneyShort(v) : number(v)) : this.getLabelForValue(v)}},border:{display:false}},
        y:{grid:{color:"rgba(150,165,175,.10)"},ticks:{color:"#aeb9be",font:{size:9},callback: function(v) {return opts.horizontal ? this.getLabelForValue(v) : (isMoney ? moneyShort(v) : number(v))}},border:{display:false}}
      }
    }
  });
}
function updateMetrics(d) {
  $("kpiRecords").textContent = number(d.total_records);
  $("kpiRevenue").textContent = moneyCr(d.total_revenue);
  $("kpiExpenses").textContent = moneyCr(d.total_expenses);
  $("kpiProfit").textContent = moneyCr(d.net_profit);
  $("kpiMargin").textContent = pct(d.profit_margin);
  $("kpiRating").textContent = d.rated_records ? d.average_rating.toFixed(2) : "N/A";
  $("ratingCount").textContent = number(d.rated_records) + " completed jobs rated";
  $("recordMeta").textContent = number(d.total_records) + " RECORDS";
  $("opCompleted").textContent = number(d.completed);
  $("opPending").textContent = number(d.pending);
  $("opProgress").textContent = number(d.in_progress);
  $("opCancelled").textContent = number(d.cancelled);
  $("financeProfit").textContent = moneyCr(d.net_profit);
  $("financeMargin").textContent = pct(d.profit_margin);
  $("vehicleRating").textContent = d.rated_records ? d.average_rating.toFixed(2)+" / 5" : "N/A";
  $("ratedRecords").textContent = number(d.rated_records);
  $("vehicleTypeCount").textContent = d.vehicle_types.labels.length;
  $("brandCount").textContent = d.brand_count;
  $("explorerRows").textContent = number(d.total_records) + " ROWS";
}
function updateCharts(d) {
  makeChart("revenueTrend","line",d.monthly_revenue.labels,d.monthly_revenue.values,{money:true,label:"Recorded value"});
  makeChart("financeTrend","line",d.monthly_revenue.labels,d.monthly_revenue.values,{money:true,label:"Recorded value"});
  makeChart("serviceMix","doughnut",d.service_mix.labels,d.service_mix.values,{label:"Service jobs"});
  makeChart("serviceStatus","bar",d.service_status.labels,d.service_status.values,{label:"Service jobs"});
  makeChart("vehicleTypes","bar",d.vehicle_types.labels,d.vehicle_types.values,{horizontal:true,label:"Service jobs"});
  makeChart("opsStatus","doughnut",d.service_status.labels,d.service_status.values,{label:"Service jobs"});
  makeChart("locationJobs","bar",d.location_services.labels,d.location_services.values,{label:"Service jobs"});
  makeChart("opsMix","polarArea",d.service_mix.labels,d.service_mix.values,{label:"Service jobs"});
  makeChart("durationChart","bar",d.duration_by_service.labels,d.duration_by_service.values,{label:"Average hours"});
  makeChart("expenseMix","doughnut",d.expense_mix.labels,d.expense_mix.values,{money:true,label:"Estimated expenses"});
  makeChart("paymentRevenue","bar",d.payment_revenue.labels,d.payment_revenue.values,{money:true,label:"Recorded value"});
  makeChart("topBrands","bar",d.top_brands.labels,d.top_brands.values,{horizontal:true,label:"Service jobs"});
  makeChart("ratingDistribution","bar",d.rating_distribution.labels,d.rating_distribution.values,{label:"Rated services"});
  makeChart("payMode","doughnut",d.payment_revenue.labels,d.payment_revenue.values,{money:true,label:"Recorded value"});
  makeChart("payExpenses","doughnut",d.expense_mix.labels,d.expense_mix.values,{money:true,label:"Estimated expenses"});
}
async function refreshDashboard() {
  try {
    const params = filterParams();
    const data = await getJSON("/api/summary?"+params.toString());
    updateMetrics(data); updateCharts(data);
    currentPage = 1;
    if (activeView === "explorer") loadTable();
  } catch(e) { showToast("Unable to refresh dashboard. Check that the Python server is running.",true); }
}
async function loadFilters() {
  const d = await getJSON("/api/filters");
  const sets = [
    ["filterVehicle",d.vehicle_types],["filterService",d.service_types],
    ["filterStatus",d.statuses],["filterPayment",d.payment_modes]
  ];
  sets.forEach(([id,items]) => {
    const select=$(id);
    while (select.options.length > 1) select.remove(1);
    items.forEach(item=>{const opt=document.createElement("option");opt.value=item;opt.textContent=item;select.appendChild(opt);});
  });
}
function switchView(view) {
  activeView = view;
  document.querySelectorAll(".view-section").forEach(s=>s.classList.toggle("active",s.id==="view-"+view));
  document.querySelectorAll(".nav-item").forEach(b=>b.classList.toggle("active",b.dataset.view===view));
  const active = document.querySelector(`.nav-item[data-view="${view}"] span:nth-child(2)`);
  $("breadcrumbTitle").textContent = active ? active.textContent.toUpperCase() : view.toUpperCase();
  if (view==="explorer") loadTable();
  if (window.innerWidth<850) $("sidebar").classList.remove("open");
}
async function loadTable() {
  try {
    const params = filterParams(); params.set("page",currentPage); params.set("page_size",12); params.set("q",$("tableSearch").value.trim());
    const data = await getJSON("/api/table?"+params.toString());
    const head=$("tableHead"), body=$("tableBody");
    head.innerHTML="<tr>"+data.columns.map(c=>`<th>${escapeHtml(c)}</th>`).join("")+"</tr>";
    body.innerHTML=data.rows.length ? data.rows.map(row=>"<tr>"+data.columns.map(c=>`<td>${escapeHtml(row[c]===null?"—":String(row[c]))}</td>`).join("")+"</tr>").join("") : '<tr><td colspan="22">No matching records found.</td></tr>';
    $("tableInfo").textContent=`Showing ${data.rows.length ? (currentPage-1)*12+1 : 0}–${Math.min(currentPage*12,data.total)} of ${number(data.total)} records`;
    $("pageInfo").textContent=`${data.page} / ${data.pages}`;
    $("prevPage").disabled=data.page<=1; $("nextPage").disabled=data.page>=data.pages;
    currentPages=data.pages;
  } catch(e) { showToast("Could not load the data table.",true); }
}
function escapeHtml(v){return v.replace(/[&<>"']/g,m=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[m]));}
async function uploadFile(file) {
  if (!file) return;
  const form = new FormData(); form.append("dataset",file);
  showToast("Uploading and validating dataset...");
  try {
    const res=await fetch("/api/upload",{method:"POST",body:form});
    const data=await res.json();
    if(!res.ok) throw new Error(data.error || "Upload failed");
    document.querySelectorAll(".filter-bar select").forEach(s=>s.value="");
    await loadFilters();
    await refreshDashboard();
    showToast(`${number(data.records)} records loaded successfully.`);
  } catch(e) { showToast(e.message,true); }
}
function setupEvents() {
  document.querySelectorAll(".nav-item").forEach(b=>b.addEventListener("click",()=>switchView(b.dataset.view)));
  document.querySelectorAll("[data-jump]").forEach(b=>b.addEventListener("click",()=>switchView(b.dataset.jump)));
  ["filterVehicle","filterService","filterStatus","filterPayment"].forEach(id=>$(id).addEventListener("change",refreshDashboard));
  $("resetFilters").addEventListener("click",()=>{["filterVehicle","filterService","filterStatus","filterPayment"].forEach(id=>$(id).value="");refreshDashboard();});
  $("heroUpload").addEventListener("click",()=>$("datasetInput").click());
  $("explorerUpload").addEventListener("click",()=>$("datasetInput").click());
  $("datasetInput").addEventListener("change",e=>uploadFile(e.target.files[0]));
  $("downloadData").addEventListener("click",()=>window.location="/api/download?"+filterParams().toString());
  $("prevPage").addEventListener("click",()=>{if(currentPage>1){currentPage--;loadTable();}});
  $("nextPage").addEventListener("click",()=>{if(currentPage<currentPages){currentPage++;loadTable();}});
  $("tableSearch").addEventListener("input",()=>{clearTimeout(searchTimer);searchTimer=setTimeout(()=>{currentPage=1;loadTable();},250);});
  $("mobileMenu").addEventListener("click",()=>$("sidebar").classList.toggle("open"));
}
(async function init(){
  setupEvents();
  try { await loadFilters(); await refreshDashboard(); } catch(e) { showToast("Backend connection failed. Start the Flask server using python app.py.",true); }
})();

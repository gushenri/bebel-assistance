import './style.css';
import { createAmbientMotion } from './ambient-motion';
import chromeArt from './assets/chrome.webp';
import orbitArt from './assets/orbit.webp';
import ribbonArt from './assets/ribbon.webp';
import crystalArt from './assets/crystal.webp';
import bebel from './assets/bebel.webp';
import curious from './assets/bebel-curious.webp';
import attentive from './assets/bebel-attentive.webp';
import happy from './assets/bebel-happy.webp';
import sleeping from './assets/bebel-sleeping.webp';
import logo from '../../img_marca/bebel-logo-fundo-escuro.svg';
import symbol from '../../img_marca/bebel-simbolo-rosa.svg';
import { createCompanionState, stateLabels, type CompanionState, type ExperienceMode } from './companion-state';
import { sendMessage } from './agent-client';

const paths: Record<string, string> = {
 companion:'M12 3v3m0 12v3M3 12h3m12 0h3M7 7l2 2m6 6 2 2M7 17l2-2m6-6 2-2',
 chat:'M4 4h16v12H9l-5 4Z', agenda:'M4 6h16v15H4ZM8 3v6m8-6v6M4 11h16',
 tasks:'m4 7 2 2 4-5m3 3h7M4 15l2 2 4-5m3 3h7', mail:'M3 5h18v14H3Zm0 0 9 8 9-8',
 settings:'M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8ZM12 2v3m0 14v3M2 12h3m14 0h3M5 5l2 2m10 10 2 2M5 19l2-2M17 7l2-2',
 grid:'M4 4h6v6H4Zm10 0h6v6h-6ZM4 14h6v6H4Zm10 0h6v6h-6Z', close:'m6 6 12 12M6 18 18 6', arrow:'M5 12h14m-6-6 6 6-6 6', search:'M10 3a7 7 0 1 0 0 14 7 7 0 0 0 0-14Zm5 12 6 6', moon:'M20 14A9 9 0 0 1 10 3a9 9 0 1 0 10 11Z', focus:'M3 9V3h6m6 0h6v6M3 15v6h6m6 0h6v-6', expand:'M4 9V4h5m6 0h5v5M4 15v5h5m6 0h5v-5', bell:'M5 17h14l-2-4V9a5 5 0 0 0-10 0v4Zm5 3h4', mic:'M9 5a3 3 0 0 1 6 0v7a3 3 0 0 1-6 0ZM5 11v1a7 7 0 0 0 14 0v-1m-7 8v3', plus:'M12 5v14M5 12h14'
};
const icon = (name: string) => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${`<path d="${paths[name] ?? paths.grid}"/>`}</svg>`;
const app = document.querySelector<HTMLDivElement>('#app')!;
app.innerHTML = `
<main class="experience" data-mode="companion" data-period="evening">
 <div class="environment" aria-hidden="true"><div class="ambient-glow"></div><canvas id="ambient-particles"></canvas><div class="energy-wave wave-one"></div><div class="energy-wave wave-two"></div><div class="pointer-light" data-motion-depth="18"></div><div class="horizon"></div></div>
 <div class="graphic-world" aria-hidden="true"><div class="graphic-object graphic-chrome" data-motion-depth="-22"><img src="${chromeArt}" alt="" width="400" height="400"></div><div class="graphic-object graphic-orbit" data-motion-depth="32"><img src="${orbitArt}" alt="" width="400" height="400"></div><div class="graphic-object graphic-ribbon" data-motion-depth="-14"><img src="${ribbonArt}" alt="" width="400" height="400"></div><div class="graphic-object graphic-crystal" data-motion-depth="24"><img src="${crystalArt}" alt="" width="400" height="400"></div></div>
 <header class="system-bar"><img class="brand" src="${logo}" alt="Bebel" width="130" height="43"><span class="system-caption">SEU UNIVERSO PESSOAL</span><div class="system-right"><time id="clock"></time><button data-open="Notificações" aria-label="Notificações">${icon('bell')}</button><button data-open="Configurações" aria-label="Configurações">${icon('settings')}</button><span class="user-mark" aria-label="Gustavo">G</span></div></header>
 <section class="companion-stage" aria-label="Companion Mode"><div class="orbit orbit-back" aria-hidden="true"></div><div class="stage-floor" aria-hidden="true"></div><div class="mascot-motion"><img id="mascot" src="${bebel}" alt="Bebel com seus laços ciano e cadeira de rodas cromada com detalhes rosa." width="900" height="985" fetchpriority="high"></div><div class="orbit orbit-front" aria-hidden="true"></div></section>
 <div class="welcome"><p class="eyebrow">UM ESPAÇO SÓ NOSSO</p><h1>Que bom ter <br>você por perto<span>.</span></h1><p>Inteligência com alma.</p></div>
 <aside class="presence"><span class="presence-line"></span><p class="eyebrow">BEBEL / COMPANION</p><p id="state-label" role="status">Estou por aqui</p><span class="small-text" id="connection">Conexão verificada ao enviar</span></aside>
 <div class="mode-switch" role="group" aria-label="Modo de experiência"><button data-mode="companion" aria-pressed="true">${icon('companion')}<span>Companion</span></button><button data-mode="focus" aria-pressed="false">${icon('focus')}<span>Foco</span></button><button data-mode="ambient" aria-pressed="false">${icon('moon')}<span>Ambiente</span></button></div>
 <section class="interaction" aria-label="Comunicação com a Bebel"><div id="reply-preview" hidden><span id="reply-author">BEBEL</span><button id="dismiss-reply" aria-label="Recolher resposta">×</button><p></p><button data-open="Conversas">Expandir conversa ↗</button></div><div class="suggestions"><button data-prompt="Quais são meus compromissos de hoje?">Minha agenda ${icon('arrow')}</button><button data-prompt="Liste minhas tarefas pendentes">Minhas tarefas ${icon('arrow')}</button><button data-open="Módulos">Explorar ${icon('plus')}</button></div><form id="composer"><button type="button" data-unavailable="Anexos ainda não são aceitos pela API." aria-label="Anexar arquivo">${icon('plus')}</button><label class="sr-only" for="message">Mensagem para Bebel</label><textarea id="message" rows="1" maxlength="4000" placeholder="Converse com a Bebel…" required></textarea><button type="button" data-unavailable="Voz ainda não integrada. Seu microfone está desligado." aria-label="Voz indisponível, microfone desligado">${icon('mic')}</button><button class="send" type="submit" aria-label="Enviar mensagem">${icon('arrow')}</button><button type="button" id="stop" hidden aria-label="Interromper espera">■</button></form><p id="feedback" role="status">Texto pela API local · sem histórico persistente</p></section>
 <nav class="dock" aria-label="Navegação principal"><button data-home aria-label="Companion" aria-current="page"><img src="${symbol}" alt="" width="28" height="24"></button><span class="dock-divider"></span>${[['Conversas','chat'],['Agenda','agenda'],['Tarefas','tasks'],['E-mails','mail'],['Módulos','grid']].map(([name,i])=>`<button data-open="${name}" aria-label="${name}" title="${name}">${icon(i)}</button>`).join('')}<span class="dock-divider"></span><button id="command-trigger" aria-label="Buscar comandos" title="Comandos (⌘K)">${icon('search')}<kbd>⌘K</kbd></button></nav>
 <div class="system-bottom"><span>AMBIENTE PRIVADO <i></i></span><button id="motion" aria-pressed="false">Ⅱ Pausar movimento</button></div>
 <section class="spatial-panel" hidden aria-labelledby="panel-title"><header><div><p class="eyebrow">SEU ESPAÇO</p><h2 id="panel-title"></h2></div><div><button id="pin" aria-label="Fixar painel" aria-pressed="false">Fixar</button><button id="expand" aria-label="Expandir painel">${icon('expand')}</button><button id="close-panel" aria-label="Fechar painel">${icon('close')}</button></div></header><div id="panel-content"></div></section>
 <dialog id="commands" aria-labelledby="command-title"><header><h2 id="command-title">Onde vamos?</h2><button id="close-commands" aria-label="Fechar comandos">${icon('close')}</button></header><input id="command-search" aria-label="Buscar módulo" placeholder="Buscar um espaço…" autocomplete="off"><div id="command-list"></div><p class="small-text">Esc para voltar ao Companion</p></dialog>
</main>`;
const root = document.querySelector<HTMLElement>('.experience')!;
const ambientMotion=createAmbientMotion(document.querySelector<HTMLCanvasElement>('#ambient-particles')!,[...document.querySelectorAll<HTMLElement>('[data-motion-depth]')]);
const $ = <T extends HTMLElement = HTMLElement>(selector: string) => document.querySelector<T>(selector)!;
const mascot = $<HTMLImageElement>('#mascot');
const poses: Partial<Record<CompanionState,string>> = { curious, thinking: attentive, happy, sleeping, protective: attentive };
const companion = createCompanionState(state => { root.dataset.state=state; $('#state-label').textContent=stateLabels[state]; mascot.src=poses[state] ?? bebel; mascot.alt=`Bebel em sua cadeira de rodas. Estado: ${stateLabels[state]}.`; });
const message = $<HTMLTextAreaElement>('#message');
const panel = $('.spatial-panel');
const content = $('#panel-content');
const modules = ['Companion','Conversas','E-mails','Agenda','Redes sociais','Notícias','Tarefas','Automações','Memória','Notificações','Integrações','Configurações'];
const history: {role:string; text:string}[] = [];
let mode: ExperienceMode = 'companion', pinned=false, lastTrigger: HTMLElement | null=null;
const note = (text: string) => { $('#feedback').textContent=text; };
function renderHistory() { content.replaceChildren(); if (!history.length) { content.innerHTML='<p class="empty-title">Uma conversa começa aqui.</p><p>Suas mensagens desta sessão aparecerão neste espaço. A API atual recebe cada pergunta de forma independente.</p>'; return; } for (const item of history) { const row=document.createElement('article'); row.className='history-message'; const label=document.createElement('span'); label.textContent=item.role; const p=document.createElement('p'); p.textContent=item.text; row.append(label,p); content.append(row); } content.scrollTop=content.scrollHeight; }
function closePanel() { panel.hidden=true; root.classList.remove('panel-open'); panel.classList.remove('expanded'); lastTrigger?.focus(); }
function setMode(next: ExperienceMode) { mode=next; ambientMotion.setMode(mode); root.dataset.mode=mode; document.querySelectorAll<HTMLButtonElement>('[data-mode]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.mode===mode))); if(mode!=='chat' && !pinned) closePanel(); }
function openPanel(name: string) {
 lastTrigger=document.activeElement as HTMLElement; panel.hidden=false; root.classList.add('panel-open'); $('#panel-title').textContent=name; content.replaceChildren();
 if(name==='Conversas') renderHistory();
 else if(name==='Módulos') { content.innerHTML='<p>Seus espaços, quando precisar.</p><div class="module-grid">'+modules.map(n=>`<button data-module="${n}">${icon(n==='Agenda'?'agenda':n==='Conversas'?'chat':'grid')}<span>${n}</span></button>`).join('')+'</div>'; }
 else if(name==='Configurações') { content.innerHTML=`<p class="empty-title">No seu ritmo.</p><label class="setting">Iluminação<select id="period"><option value="auto">Pelo horário local</option><option value="morning">Manhã</option><option value="afternoon">Tarde</option><option value="evening">Entardecer</option><option value="night">Noite</option></select></label><p class="small-text">A iluminação mantém a paleta oficial em todos os períodos.</p><button class="text-action" id="settings-motion">Pausar ou retomar movimento</button><br><button class="text-action" id="chat-mode">Abrir Chat Mode ↗</button><p>Voice Mode e Mini Companion dependem de integrações futuras. Nenhum microfone é acessado.</p>`; $<HTMLSelectElement>('#period').value=periodChoice; $('#period').addEventListener('change',e=>{periodChoice=(e.target as HTMLSelectElement).value; updatePeriod();}); $('#settings-motion').onclick=()=>{paused=!paused;motion();}; $('#chat-mode').onclick=()=>{setMode('chat');openPanel('Conversas');panel.classList.add('expanded');}; }
 else if(name==='Agenda'||name==='Tarefas') { content.innerHTML=`<p class="empty-title">${name==='Agenda'?'Um pouco de espaço para o seu dia.':'Um próximo passo de cada vez.'}</p><p>Consulte pela conversa. A disponibilidade e a fonte dos dados dependem da configuração do servidor; tarefas existentes usam dados simulados.</p><button class="text-action" id="query-module">Preparar consulta ↗</button>`; $('#query-module').onclick=()=>{message.value=name==='Agenda'?'Quais são meus compromissos de hoje?':'Liste minhas tarefas pendentes'; closePanel();message.focus();}; }
 else { const descriptions:Record<string,string>={'Integrações':'A conversa usa /messages na API local. Provedor e Google Calendar são configurados exclusivamente no servidor. Nenhuma credencial é recebida pela interface.','Notificações':'Nenhuma notificação recebida nesta sessão. Não há serviço de notificações conectado.','Automações':'Motor de automações ainda não integrado. Nenhuma ação está em execução e nenhuma autorização está pendente.','Memória':'Memória persistente ainda não integrada. As mensagens desta sessão são descartadas ao recarregar.'}; content.innerHTML='<p class="empty-title">'+(descriptions[name]?'Seu espaço pessoal.':'Este espaço ainda está sendo preparado.')+'</p><p></p>'; content.querySelector('p:last-child')!.textContent=descriptions[name] ?? `${name} ainda não integrado. Nenhuma conta foi consultada ou conteúdo publicado.`; }
 $('#panel-title').setAttribute('tabindex','-1'); $('#panel-title').focus();
}
document.addEventListener('click',e=>{const b=(e.target as HTMLElement).closest<HTMLElement>('button');if(!b)return;if(b.dataset.open)openPanel(b.dataset.open);if(b.dataset.module){if(b.dataset.module==='Companion')closePanel();else openPanel(b.dataset.module);}if(b.dataset.prompt){message.value=b.dataset.prompt;message.focus();companion.set('curious');}if(b.hasAttribute('data-home')){setMode('companion');closePanel();}if(b.dataset.mode)setMode(b.dataset.mode as ExperienceMode);if(b.dataset.unavailable)note(b.dataset.unavailable);});
$('#close-panel').onclick=closePanel; $('#expand').onclick=()=>panel.classList.toggle('expanded'); $('#pin').onclick=()=>{pinned=!pinned;$('#pin').setAttribute('aria-pressed',String(pinned));$('#pin').textContent=pinned?'Fixado':'Fixar';};
const commands=$<HTMLDialogElement>('#commands');
function commandList(filter=''){ $('#command-list').replaceChildren();modules.filter(n=>n.toLocaleLowerCase('pt-BR').includes(filter.toLocaleLowerCase('pt-BR'))).forEach(n=>{const b=document.createElement('button');b.textContent=n;b.onclick=()=>{commands.close();if(n==='Companion')closePanel();else openPanel(n);};$('#command-list').append(b);}); }
function showCommands(){commandList();commands.showModal();$('#command-search').focus();}
$('#command-trigger').onclick=showCommands;$('#close-commands').onclick=()=>commands.close();$('#command-search').oninput=e=>commandList((e.target as HTMLInputElement).value);
document.addEventListener('keydown',e=>{if((e.metaKey||e.ctrlKey)&&e.key==='k'){e.preventDefault();commands.open?commands.close():showCommands();}if(e.key==='Escape'&&!commands.open){closePanel();setMode('companion');}});
let pending: AbortController | undefined;
message.oninput=()=>{if(!pending)companion.set(message.value.trim()?'curious':'idle');};
message.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.shiftKey&&!e.isComposing){e.preventDefault();$<HTMLFormElement>('#composer').requestSubmit();}});
$('#stop').onclick=()=>pending?.abort(); $('#dismiss-reply').onclick=()=>{$('#reply-preview').hidden=true;};
$('#composer').addEventListener('submit',async e=>{
 e.preventDefault();if(pending)return;const text=message.value.trim();if(!text)return;
 if(history.length>=40){note('Limite de 20 mensagens nesta sessão. Recarregue para começar outra.');return;} const request=new AbortController();pending=request;const timeout=setTimeout(()=>request.abort('timeout'),45000);
 history.push({role:'VOCÊ',text});message.value='';companion.set('thinking');$('#composer').setAttribute('aria-busy','true');$<HTMLButtonElement>('.send').hidden=true;$('#stop').hidden=false;note('Aguardando a API local…');
 if(!panel.hidden&&$('#panel-title').textContent==='Conversas')renderHistory();
 try {const result=await sendMessage(text,request.signal);const reply=result.status==='replied'?result.reply:result.detail;history.push({role:result.status==='replied'?'BEBEL':'SISTEMA',text:reply});$('#reply-preview').hidden=false;$('#reply-preview p').textContent=reply;$('#reply-author').textContent=result.status==='replied'?'BEBEL':'SISTEMA';companion.set(result.status==='replied'?'happy':'offline');$('#connection').textContent=result.status==='replied'?`Modelo: ${result.model}`:'API disponível · IA desligada';note(result.status==='replied'?'Resposta recebida · confira informações importantes':'A mensagem foi recebida, sem processamento por IA.');}
 catch(error){const stopped=request.signal.aborted;const text=stopped?(request.signal.reason==='timeout'?'O tempo de espera terminou.':'Espera interrompida. O servidor pode terminar a operação já iniciada.'):(error instanceof Error?error.message:'Falha de conexão.');note(text);history.push({role:'SISTEMA',text});companion.set(stopped?'idle':'error');$('#connection').textContent='Sem confirmação de resposta';}
 finally{clearTimeout(timeout);pending=undefined;$('#composer').setAttribute('aria-busy','false');$<HTMLButtonElement>('.send').hidden=false;$('#stop').hidden=true;if(!panel.hidden&&$('#panel-title').textContent==='Conversas')renderHistory();}
});
let periodChoice='auto';
function updatePeriod(){const hour=new Date().getHours();root.dataset.period=periodChoice==='auto'?(hour<6?'night':hour<12?'morning':hour<17?'afternoon':hour<21?'evening':'night'):periodChoice;}
function clock(){$('#clock').textContent=new Intl.DateTimeFormat('pt-BR',{hour:'2-digit',minute:'2-digit'}).format(new Date());if(periodChoice==='auto')updatePeriod();}clock();const clockTimer=setInterval(clock,30000);
const reduced=matchMedia('(prefers-reduced-motion: reduce)');let paused=reduced.matches;
function motion(){ambientMotion.setPaused(paused);root.classList.toggle('still',paused);$('#motion').setAttribute('aria-pressed',String(paused));$('#motion').textContent=paused?'▷ Ativar movimento':'Ⅱ Pausar movimento';}motion();$('#motion').onclick=()=>{paused=!paused;motion();};reduced.onchange=()=>{paused=reduced.matches;motion();};
if(import.meta.hot)import.meta.hot.dispose(()=>{pending?.abort();clearInterval(clockTimer);ambientMotion.dispose();});

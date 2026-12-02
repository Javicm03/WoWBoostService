<script setup lang="ts">
import { motion } from 'motion-v'
import { ArrowRight, ShieldCheck } from 'lucide-vue-next'

const { openAgent } = useAgentChat()

useHead({
  title: 'Privacidad y confianza | Azeroth Boosters',
  meta: [{ name: 'description', content: 'Consulta cómo tratamos las conversaciones y solicitudes de contacto en el prototipo de Azeroth Boosters.' }],
})
</script>

<template>
  <div class="site-shell privacy-page">
    <main>
      <motion.section class="privacy-hero" :initial="{ opacity: 0, y: 16 }" :animate="{ opacity: 1, y: 0 }" :transition="{ duration: 0.5, ease: [0.22, 1, 0.36, 1] }">
        <div class="container privacy-hero-inner">
          <div class="eyebrow"><span class="eyebrow-line" /> INFORMACIÓN LEGAL <span class="eyebrow-divider"></span></div>
          <h1>Tu cuenta es tuya.<br /><em>Tus datos también.</em></h1>
          <p>Explicamos qué información puede llegar al equipo cuando hablas con Azeroth Boosters y cómo la usamos en este prototipo académico.</p>
        </div>
      </motion.section>

      <motion.section class="privacy-layout container" :initial="{ opacity: 0, y: 22 }" :whileInView="{ opacity: 1, y: 0 }" :inViewOptions="{ once: true, amount: 0.1 }" :transition="{ duration: 0.55, ease: [0.22, 1, 0.36, 1] }">
        <aside class="privacy-aside">
          <span class="aside-label">PRIVACIDAD</span>
          <p>Claridad antes de<br /><em>cada encargo.</em></p>
          <NuxtLink to="/" class="back-link">Volver al inicio <ArrowRight :size="15" /></NuxtLink>
        </aside>

        <article class="privacy-content">
          <div class="privacy-notice"><ShieldCheck :size="20" /><p><strong>Importante:</strong> nunca envíes contraseñas, códigos de autenticación, tokens, datos bancarios ni acceso a tu cuenta. No los necesitamos para orientarte.</p></div>

          <motion.section :initial="{ opacity: 0, y: 16 }" :whileInView="{ opacity: 1, y: 0 }" :inViewOptions="{ once: true, amount: 0.25 }" :transition="{ duration: 0.4 }">
            <span class="section-number">01</span>
            <div><h2>Alcance de esta política</h2><p>Esta página describe el tratamiento de datos en Azeroth Boosters, un proyecto académico con servicios y datos de contacto de demostración. Las referencias de precios proceden de anuncios públicos de terceros y no son tarifas propias. No representa una oferta comercial real ni sustituye asesoramiento jurídico.</p><p>La política se aplica al asistente conversacional, al formulario de solicitud de la página de boosters y a la navegación de este sitio.</p></div>
          </motion.section>

          <motion.section :initial="{ opacity: 0, y: 16 }" :whileInView="{ opacity: 1, y: 0 }" :inViewOptions="{ once: true, amount: 0.25 }" :transition="{ duration: 0.4 }">
            <span class="section-number">02</span>
            <div><h2>Qué datos podemos recibir</h2><p>Solo tratamos la información necesaria para entender una petición y responderla:</p><ul><li><strong>Conversaciones:</strong> los mensajes que escribas en el asistente y el historial necesario para mantener el contexto.</li><li><strong>Solicitudes de contacto:</strong> nombre, correo electrónico, servicio elegido y los detalles opcionales que decidas compartir.</li><li><strong>Datos técnicos mínimos:</strong> información necesaria para que la aplicación funcione y para gestionar la sesión.</li></ul><p>Las conversaciones del agente se guardan localmente en el navegador para que puedas retomarlas. Puedes crear, seleccionar y borrar conversaciones desde el propio agente. Borrarlas elimina la copia local de ese navegador; este prototipo no ofrece recuperación entre dispositivos.</p><p>Te recomendamos describir únicamente tu objetivo, presupuesto orientativo, región, modalidad y disponibilidad.</p></div>
          </motion.section>

          <motion.section :initial="{ opacity: 0, y: 16 }" :whileInView="{ opacity: 1, y: 0 }" :inViewOptions="{ once: true, amount: 0.25 }" :transition="{ duration: 0.4 }">
            <span class="section-number">03</span>
            <div><h2>Para qué usamos la información</h2><p>Usamos los datos para responder a tus preguntas, preparar una propuesta orientativa, revisar una solicitud con una persona del equipo y ponernos en contacto contigo cuando nos hayas facilitado un medio para hacerlo.</p><p>El asistente no cobra, no confirma pedidos y no realiza reservas automáticas. El precio y la disponibilidad se revisan contigo antes de empezar.</p></div>
          </motion.section>

          <motion.section :initial="{ opacity: 0, y: 16 }" :whileInView="{ opacity: 1, y: 0 }" :inViewOptions="{ once: true, amount: 0.25 }" :transition="{ duration: 0.4 }">
            <span class="section-number">04</span>
            <div><h2>Revisión humana y proveedores</h2><p>Una conversación puede enviarse al backend de la aplicación junto con su historial y un identificador de sesión para generar una respuesta. Las solicitudes claras pueden quedar como borradores pendientes de revisión humana.</p><p>Cuando envías el formulario de boosters, los datos se utilizan para preparar una respuesta por correo y recibirás una confirmación en la dirección que has indicado. Esa confirmación solo acredita la recepción de la solicitud; no confirma precio, disponibilidad, reserva ni contratación. Tu nombre, correo, servicio y detalles solo se comparten con el booster elegido si marcas expresamente la casilla de consentimiento del formulario.</p><p>En el agente conversacional, solo después de que aceptes expresamente se envía al equipo un correo con la información necesaria para revisar tu solicitud y responderte, incluido el método de contacto que proporcionaste. Un modelo secundario procesa el historial pertinente para prepararlo y no debe recibir ni conservar contraseñas, tokens, códigos ni datos de pago.</p><p>Los servicios técnicos que intervienen solo deben recibir la información necesaria para prestar esa función.</p></div>
          </motion.section>

          <motion.section :initial="{ opacity: 0, y: 16 }" :whileInView="{ opacity: 1, y: 0 }" :inViewOptions="{ once: true, amount: 0.25 }" :transition="{ duration: 0.4 }">
            <span class="section-number">05</span>
            <div><h2>Conservación y seguridad</h2><p>Conservamos la información solo mientras sea necesaria para responder, revisar una solicitud o mantener el funcionamiento del prototipo. En un entorno académico, los datos deben considerarse de prueba y no deben contener información sensible o real.</p><p>Aplicamos medidas razonables de minimización y ocultación de datos sensibles en el procesamiento. Aun así, la mejor protección es no introducir credenciales, información de pago ni datos que no sean necesarios.</p></div>
          </motion.section>

          <motion.section :initial="{ opacity: 0, y: 16 }" :whileInView="{ opacity: 1, y: 0 }" :inViewOptions="{ once: true, amount: 0.25 }" :transition="{ duration: 0.4 }">
            <span class="section-number">06</span>
            <div><h2>Tus derechos</h2><p>Puedes solicitar información sobre los datos asociados a una petición, pedir su corrección o solicitar su eliminación. También puedes oponerte a un uso concreto o pedir que se limite el tratamiento cuando corresponda.</p><p>Para este prototipo, puedes plantear cualquier solicitud a través del mismo canal de contacto utilizado para la petición original. No inventes datos personales para contactar: recuerda que los datos legales mostrados aquí son ficticios.</p></div>
          </motion.section>

          <motion.section :initial="{ opacity: 0, y: 16 }" :whileInView="{ opacity: 1, y: 0 }" :inViewOptions="{ once: true, amount: 0.25 }" :transition="{ duration: 0.4 }">
            <span class="section-number">07</span>
            <div><h2>Actualizaciones</h2><p>Podemos actualizar esta página cuando cambie el funcionamiento del proyecto. La versión visible será siempre la referencia aplicable a este prototipo.</p><p>Última actualización: 30 de noviembre de 2026.</p></div>
          </motion.section>
        </article>
      </motion.section>

      <motion.section class="privacy-cta container" :initial="{ opacity: 0, y: 22 }" :whileInView="{ opacity: 1, y: 0 }" :inViewOptions="{ once: true, amount: 0.2 }" :transition="{ duration: 0.55, ease: [0.22, 1, 0.36, 1] }"><div><div class="eyebrow">¿TIENES ALGUNA DUDA?</div><h2>Hablemos con<br /><em>transparencia.</em></h2></div><Button @click="openAgent()" size="sm" class="nav-cta">Hablar con el asistente <ArrowRight :size="15" /></Button></motion.section>
    </main>

    <footer class="container footer"><NuxtLink to="/" class="brand"><img class="brand-logo brand-logo-footer" src="/images/azeroth-boosters-logo.png" alt="" /><span>AZEROTH<span class="brand-sub">BOOSTERS</span></span></NuxtLink><span>Proyecto académico · Referencias de mercado de terceros</span><NuxtLink to="/privacidad" aria-current="page">Privacidad y confianza</NuxtLink><span>© 2026 Azeroth Boosters</span></footer>
  </div>
</template>

<style scoped>
.nav-wrap{height:88px;display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid #c29a5c33;position:relative;z-index:4}.brand{display:flex;align-items:center;gap:11px;color:#e8e1d2;font:700 .78rem 'DM Sans',sans-serif;letter-spacing:.17em;text-decoration:none}.brand-logo{display:block;width:68px;height:58px;object-fit:contain;flex:none;filter:drop-shadow(0 4px 10px #0008)}.brand-logo-footer{width:54px;height:46px}.brand-sub{display:block;font-size:.51rem;letter-spacing:.3em;color:#aa9c7b;margin-top:3px}.desktop-nav{display:flex;gap:34px;margin-left:60px}.desktop-nav a,.mobile-nav a{display:flex;align-items:center;gap:6px;color:#c6c0b1;text-decoration:none;font-size:.77rem;letter-spacing:.04em;transition:color .2s}.desktop-nav a:hover,.mobile-nav a:hover{color:#d6ad6d}.nav-actions{display:flex;align-items:center;gap:18px}.region-pill{color:#b5ae9f;font-size:.7rem;display:flex;align-items:center;gap:7px}.online-dot{width:7px;height:7px;border-radius:50%;background:#83a27a;display:inline-block}.mobile-menu,.mobile-nav{display:none}
.privacy-hero{border-bottom:1px solid #b48c4f33;background:linear-gradient(90deg,#111713f2,#111713d9),url('/images/azeroth-map-background.png') center 45%/cover}.privacy-hero-inner{padding:88px 0 92px}.eyebrow-divider{color:#83765e}.privacy-hero h1{max-width:800px;margin:24px 0 18px;color:#eee6d6;font:500 clamp(3.6rem,7vw,6.5rem)/.87 'Cormorant Garamond',Georgia,serif;letter-spacing:-.035em}.privacy-hero h1 em,.privacy-aside em,.privacy-cta h2 em{color:#d3ab6d;font-style:italic}.privacy-hero p{max-width:560px;color:#d0c9b9;font-size:.9rem;line-height:1.8}.privacy-layout{display:grid;grid-template-columns:230px minmax(0,760px);gap:clamp(50px,9vw,130px);padding-top:88px;padding-bottom:75px}.privacy-aside{align-self:start;position:sticky;top:28px;border-left:1px solid #bd914b;padding:5px 0 10px 17px}.aside-label{color:#c9a366;font:500 .72rem 'DM Sans';letter-spacing:.16em}.privacy-aside p{margin:17px 0 28px;color:#c8c0af;font:500 1.45rem/1.05 'Cormorant Garamond',serif}.back-link{display:inline-flex;align-items:center;gap:8px;color:#d2ab6b;font-size:.7rem;text-decoration:none}.privacy-content{min-width:0}.privacy-notice{display:flex;align-items:flex-start;gap:13px;margin-bottom:46px;padding:17px 18px;border:1px solid #bd914b77;background:#1b241d;color:#c8d0bb}.privacy-notice svg{flex:none;color:#9eb18f;margin-top:2px}.privacy-notice p{margin:0;font-size:.76rem;line-height:1.7}.privacy-notice strong{color:#e4c27e}.privacy-content section{display:grid;grid-template-columns:42px minmax(0,1fr);gap:18px;padding:31px 0;border-top:1px solid #b48c4f44}.section-number{color:#c9a366;font:500 1rem 'Cormorant Garamond',serif;letter-spacing:.08em}.privacy-content h2{margin:0 0 12px;color:#e8e0ce;font:500 clamp(1.8rem,3vw,2.55rem)/1 'Cormorant Garamond',serif;letter-spacing:-.015em}.privacy-content p{margin:0 0 12px;color:#b7b4a8;font-size:.82rem;line-height:1.85}.privacy-content p:last-child{margin-bottom:0}.privacy-content ul{display:grid;gap:9px;margin:0 0 14px;padding-left:19px;color:#b7b4a8;font-size:.8rem;line-height:1.7}.privacy-content li::marker{color:#bd914b}.privacy-content strong{color:#d9cfbb;font-weight:600}.privacy-cta{display:flex;align-items:end;justify-content:space-between;gap:30px;padding-top:70px;padding-bottom:85px;border-top:1px solid #b48c4f33}.privacy-cta h2{margin:15px 0 0;color:#e8e0ce;font:500 clamp(2.7rem,4.7vw,4.3rem)/.9 'Cormorant Garamond',serif;letter-spacing:-.025em}.footer{display:flex;align-items:center;justify-content:space-between;border-top:1px solid #b48c4f3b;padding:20px 0 24px;color:#858478;font-size:.65rem}.footer>a:not(.brand){color:#c0b391;text-decoration:none}.footer .brand{transform:scale(.86);transform-origin:left center}
@media(max-width:900px){.desktop-nav{gap:22px;margin-left:18px}.region-pill{display:none}.privacy-layout{grid-template-columns:170px minmax(0,1fr);gap:38px}.privacy-aside{position:static}.privacy-hero-inner{padding-top:72px;padding-bottom:75px}}
@media(max-width:680px){.container{width:calc(100% - 36px)}.nav-wrap{height:72px}.desktop-nav,.nav-actions>.nav-cta{display:none}.mobile-menu{display:grid;place-items:center;border:0;background:none;cursor:pointer}.mobile-nav{position:absolute;z-index:5;display:grid;gap:0;top:64px;right:0;min-width:190px;padding:7px 14px;background:#161d17;border:1px solid #bd914b66}.mobile-nav a{padding:12px 0;border-bottom:1px solid #ffffff15}.mobile-nav a:last-child{border:0}.privacy-hero-inner{padding:68px 0 72px}.privacy-hero h1{font-size:clamp(3.4rem,14vw,5rem)}.privacy-hero p{font-size:.82rem}.privacy-layout{display:block;padding-top:55px;padding-bottom:55px}.privacy-aside{margin-bottom:38px}.privacy-aside p{margin-bottom:17px}.privacy-notice{margin-bottom:28px;padding:14px}.privacy-content section{grid-template-columns:30px minmax(0,1fr);gap:10px;padding:25px 0}.privacy-content h2{font-size:2rem}.privacy-content p,.privacy-content ul{font-size:.76rem;line-height:1.75}.privacy-cta{align-items:start;flex-direction:column;gap:22px;padding-top:55px;padding-bottom:70px}.privacy-cta h2{font-size:3rem}.footer{display:grid;grid-template-columns:1fr 1fr;gap:12px}.footer span:nth-child(2){text-align:right}.footer>a:not(.brand){text-align:right}.footer .brand-logo{width:48px;height:40px}.footer .brand{transform:scale(.82)}}
</style>

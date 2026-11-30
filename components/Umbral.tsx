// components/Umbral.tsx
'use client';

import { motion } from 'framer-motion';

export default function Umbral() {
  return (
    <motion.section
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      transition={{ duration: 0.8, ease: 'easeOut' }}
      className="text-center space-y-6 border-b border-slate-800 pb-12"
    >
      <h1 className="text-4xl md:text-6xl font-bold text-slate-100 tracking-tight">
        Zero<span className="text-cyan-400">Brain</span>
      </h1>

      <div className="max-w-3xl mx-auto space-y-4 text-lg md:text-xl leading-relaxed text-slate-400">
        <p>
          nace de una premisa simple: ¿qué pasa cuando una mente que se consideraba limitada
          deja de usar la IA como una muleta para producir más rápido, y empieza a usarla
          como un <span className="text-slate-200 font-medium">espejo lúdico para pensar</span>?
        </p>
        <p>
          Este sitio no documenta el éxito de un genio, sino el despertar de alguien que
          aprendió a jugar con sus propios puntos ciegos.
        </p>
        <p className="text-base italic text-slate-500 pt-4 border-t border-slate-800/50 mt-6">
          &ldquo;Aquí no hay verdades absolutas, solo rastros de un proceso. Te invito a recorrer
          este laberinto, perder el orden cronológico si lo necesitas, y descubrir qué
          significa ZeroBrain para ti, o qué resonancias encuentras en lo que el autor dejó escrito.&rdquo;
        </p>
      </div>
    </motion.section>
  );
}
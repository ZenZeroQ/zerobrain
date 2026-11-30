// components/Constelacion.tsx
'use client';

import { motion, type Variants } from 'framer-motion';
import type { PostData } from '@/lib/posts';


const containerVariants: Variants = {
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: { staggerChildren: 0.15, delayChildren: 0.3 },
  },
};

const itemVariants: Variants = {
  hidden: { opacity: 0, y: 20 },
  visible: { opacity: 1, y: 0, transition: { type: 'spring', stiffness: 50 } },
};


const hiloColors: Record<string, string> = {
  juego: 'border-amber-500/50 text-amber-400 shadow-amber-500/10',
  espejo: 'border-cyan-500/50 text-cyan-400 shadow-cyan-500/10',
  materializacion: 'border-emerald-500/50 text-emerald-400 shadow-emerald-500/10',
  teorico: 'border-violet-500/50 text-violet-400 shadow-violet-500/10',
  default: 'border-slate-500/50 text-slate-400 shadow-slate-500/10',
};

export default function Constelacion({ posts }: { posts: PostData[] }) {
  return (
    <section>
      <h2 className="text-sm uppercase tracking-widest text-slate-500 mb-8 text-center">
        Mapa de Procesos
      </h2>

      <motion.div
        variants={containerVariants}
        initial="hidden"
        animate="visible"
        className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6"
      >
        {posts.map((post) => {
          const colorClass = hiloColors[post.hilo] || hiloColors.default;

          return (
             <motion.a
              key={post.id}
              href={`/posts/${post.id}`}
              variants={itemVariants}
              whileHover={{ scale: 1.03, y: -5 }}
              className={`group relative block p-6 rounded-xl bg-slate-900/50 border ${colorClass} shadow-lg hover:shadow-xl transition-all duration-300 backdrop-blur-sm overflow-hidden`}
            >
              <span className={`inline-block px-2 py-1 text-xs font-bold uppercase tracking-wider rounded mb-3 bg-slate-950/80 ${colorClass.split(' ')[1]}`}>
                {post.hilo}
              </span>

              <h3 className="text-xl font-semibold text-slate-100 mb-2 group-hover:text-white transition-colors">
                {post.title}
              </h3>

              <div className="text-xs text-slate-500 space-y-1 mb-4">
                <p>Origen: {post.date}</p>
                {post.ultimaRevision && <p>Revisión: {post.ultimaRevision}</p>}
              </div>

              <div className="absolute top-4 right-4 opacity-0 group-hover:opacity-100 transition-opacity">
                <svg xmlns="http://www.w3.org/2000/svg" className="h-5 w-5 text-slate-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 7l5 5m0 0l-5 5m5-5H6" />
                </svg>
              </div>
              
            </motion.a>
          );
        })}

        {/* Nodo Fantasma: El Manifiesto */}
        <motion.a
          variants={itemVariants}
          whileHover={{ scale: 1.03, y: -5 }}
          href="/posts/manifiesto"
          className="group relative block p-6 rounded-xl bg-slate-900/30 border border-dashed border-slate-700 hover:border-slate-500 transition-all duration-300 flex flex-col justify-center items-center text-center"
        >
          <span className="text-slate-500 text-sm mb-2">Materia Oscura</span>
          <h3 className="text-lg font-medium text-slate-300">El Manifiesto (Obra 7)</h3>
          <p className="text-xs text-slate-600 mt-2">Próximamente</p>
        </motion.a>
      </motion.div>
    </section>
  );
}
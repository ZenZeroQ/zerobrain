// app/page.tsx
import { getSortedPostsData } from '@/lib/posts';
import Umbral from '@/components/Umbral';
import Constelacion from '@/components/Constelacion';

export default function Home() {
  const posts = getSortedPostsData();

  return (
    <main className="min-h-screen bg-slate-950 text-slate-300 p-6 md:p-12 font-sans selection:bg-cyan-500/30">
      <div className="max-w-5xl mx-auto space-y-16">
        <Umbral />
        <Constelacion posts={posts} />
      </div>
    </main>
  );
}
// app/posts/[id]/page.tsx
import { Suspense } from 'react';
import Link from 'next/link';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { getPostData, getSortedPostsData } from '@/lib/posts';

export function generateStaticParams() {
  const posts = getSortedPostsData();
  return posts.map((post) => ({ id: post.id }));
}

async function PostContent({ id }: { id: string }) {
  const post = getPostData(id);

  return (
    <article style={{ maxWidth: '700px', margin: '0 auto', padding: '2rem' }}>
      <h1>{post.title}</h1>
      <small>{post.date}</small>
      <hr />
      <ReactMarkdown remarkPlugins={[remarkGfm]}>
        {post.content}
      </ReactMarkdown>

      {/* Botón para volver al principio */}
      <div style={{ marginTop: '3rem', borderTop: '1px solid #333', paddingTop: '1.5rem' }}>
        <Link
          href="/"
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: '0.5rem',
            color: '#22d3ee',
            textDecoration: 'none',
            fontSize: '0.9rem',
          }}
        >
          ← Volver al firmamento
        </Link>
      </div>
    </article>
  );
}

export default function PostPage({ params }: { params: Promise<{ id: string }> }) {
  return (
    <Suspense fallback={<p style={{ padding: '2rem' }}>Encendiendo la estrella...</p>}>
      <PostContentWrapper params={params} />
    </Suspense>
  );
}

async function PostContentWrapper({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  return <PostContent id={id} />;
}
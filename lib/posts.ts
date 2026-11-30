// lib/posts.ts
import fs from 'fs';
import path from 'path';
import matter from 'gray-matter';

const postsDirectory = path.join(process.cwd(), 'posts');

export type PostData = {
  id: string;
  title: string;
  hilo: string;
  date: string;
  ultimaRevision?: string;
  resumen?: string;
  content: string;
};

export function getSortedPostsData(): PostData[] {
  const fileNames = fs.readdirSync(postsDirectory);

  return fileNames
    .filter((fileName) => fileName.endsWith('.md'))
    .map((fileName) => {
      const id = fileName.replace(/\.md$/, '');
      const fullPath = path.join(postsDirectory, fileName);
      const fileContents = fs.readFileSync(fullPath, 'utf8');
      const { data, content } = matter(fileContents);

      return {
        id,
        title: data.title ?? 'Sin título',
        hilo: data.hilo ?? 'default',
        date: data.date ?? '',
        ultimaRevision: data.ultimaRevision ?? '',
        resumen: data.resumen ?? '',
        content,
      } as PostData;
    })
    .sort((a, b) => (a.date < b.date ? 1 : -1));
}

export function getPostData(id: string): PostData {
  const fullPath = path.join(postsDirectory, `${id}.md`);
  const fileContents = fs.readFileSync(fullPath, 'utf8');
  const { data, content } = matter(fileContents);

  return {
    id,
    title: data.title ?? 'Sin título',
    hilo: data.hilo ?? 'default',
    date: data.date ?? '',
    ultimaRevision: data.ultimaRevision ?? '',
    resumen: data.resumen ?? '',
    content,
  };
}
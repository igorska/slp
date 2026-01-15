import ReactMarkdown from 'react-markdown';
import remarkBreaks from 'remark-breaks';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { vscDarkPlus } from 'react-syntax-highlighter/dist/esm/styles/prism';

interface MarkdownContentProps {
  content: string;
  className?: string;
  key?: string | number;
}

export function MarkdownContent({ content, className = '', key }: MarkdownContentProps) {
  return (
    <ReactMarkdown
      key={key}
      className={`text-gray-100 ${className}`}
      remarkPlugins={[remarkBreaks]}
      components={{
        h1: ({ children }) => (
          <h1 style={{ fontSize: '1.5rem', fontWeight: 600, marginTop: '1.5rem', marginBottom: '0.5rem', color: '#ececf1' }}>
            {children}
          </h1>
        ),
        h2: ({ children }) => (
          <h2 style={{ fontSize: '1.25rem', fontWeight: 600, marginTop: '1.25rem', marginBottom: '0.5rem', color: '#ececf1' }}>
            {children}
          </h2>
        ),
        h3: ({ children }) => (
          <h3 style={{ fontSize: '1.125rem', fontWeight: 600, marginTop: '1rem', marginBottom: '0.5rem', color: '#ececf1' }}>
            {children}
          </h3>
        ),
        h4: ({ children }) => (
          <h4 style={{ fontSize: '1rem', fontWeight: 600, marginTop: '0.75rem', marginBottom: '0.5rem', color: '#ececf1' }}>
            {children}
          </h4>
        ),
        p: ({ children }) => (
          <p style={{ marginBottom: '1rem', color: '#ececf1' }}>
            {children}
          </p>
        ),
        ul: ({ children }) => (
          <ul style={{ listStyleType: 'disc', paddingLeft: '1.5rem', marginBottom: '1rem', color: '#ececf1' }}>
            {children}
          </ul>
        ),
        ol: ({ children }) => (
          <ol style={{ listStyleType: 'decimal', paddingLeft: '1.5rem', marginBottom: '1rem', color: '#ececf1' }}>
            {children}
          </ol>
        ),
        li: ({ children }) => (
          <li style={{ marginBottom: '0.25rem', color: '#ececf1' }}>
            {children}
          </li>
        ),
        code({ node, className, children, ...props }: any) {
          const match = /language-(\w+)/.exec(className || '');
          const isInline = !match;
          return !isInline && match ? (
            <SyntaxHighlighter
              style={vscDarkPlus}
              language={match[1]}
              PreTag="div"
              customStyle={{}}
            >
              {String(children).replace(/\n$/, '')}
            </SyntaxHighlighter>
          ) : (
            <code style={{ backgroundColor: 'rgba(0, 0, 0, 0.3)', padding: '0.2em 0.4em', borderRadius: '0.25rem', fontSize: '0.9em', color: '#ececf1' }} {...props}>
              {children}
            </code>
          );
        },
        strong: ({ children }) => <strong style={{ fontWeight: 600, color: '#ececf1' }}>{children}</strong>,
        em: ({ children }) => <em style={{ fontStyle: 'italic', color: '#ececf1' }}>{children}</em>,
        blockquote: ({ children }) => (
          <blockquote style={{ borderLeft: '4px solid #565869', paddingLeft: '1rem', marginLeft: 0, marginBottom: '1rem', fontStyle: 'italic', color: '#ececf1' }}>
            {children}
          </blockquote>
        ),
        a: ({ href, children }) => (
          <a href={href} style={{ color: '#10a37f', textDecoration: 'underline' }} target="_blank" rel="noopener noreferrer">
            {children}
          </a>
        ),
      }}
    >
      {content}
    </ReactMarkdown>
  );
}

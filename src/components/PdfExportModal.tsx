import { useEffect, useRef, useState } from 'react';
import {
  Check,
  Copy,
  Download,
  ExternalLink,
  FileText,
  Loader2,
  X,
} from 'lucide-react';
import { GITHUB_REPO_URL } from '../data/requirementsData';

interface PdfExportModalProps {
  open: boolean;
  onClose: () => void;
}

const PDF_FILENAME = 'ZabanYar_Requirements_Report.pdf';
const GITHUB_PDF_RAW_URL = `${GITHUB_REPO_URL}/raw/main/docs/${PDF_FILENAME}`;
const GITHUB_PDF_VIEW_URL = `${GITHUB_REPO_URL}/blob/main/docs/${PDF_FILENAME}`;

const PDF_CHAPTERS = [
  'صفحه جلد رسمی (محمدرضا عباداله عموقین — ۴۰۳۲۳۱۱۵۱۳۲ | استاد: دکتر علی طائی‌زاده | تحلیل و طراحی نرم‌افزار ۱۴۰۵)',
  'فصل ۱ تا ۳: مقدمه و خط لوله ۱۸۰۰ پست r/duolingo، تحلیل موفقیت و نقاط ضعف دولینگو، ذینفعان، RACI و پرسوناها',
  'فصل ۴ و ۵: اهداف S.M.A.R.T.، گراف سه‌سطحی اهداف ← نیازمندی‌ها، دسته‌بندی QFD و نیازمندی‌های دامنه (DR/PR)',
  'فصل ۶ و ۷: کاتالوگ کامل ۳۳ نیازمندی عملکردی (FR-01..33 در ۱۱ ماژول)، ۹ محدودیت فنی (TC) و ۱۳ نیازمندی غیرعملکردی (NFR)',
  'فصل ۸: جدول امتیازدهی وزن‌دار ۱۴ ریکوایرمنت، تحلیل حساسیت ۵ سناریو و نقشه راه ۱۶ هفته‌ای (اسپرینت‌ها)',
  'فصل ۹ تا ۱۲: ۹ وایرفریم (۸ صفحه موبایل W-01..08 + پنل وب W-09)، ماتریس ردیابی، مدیریت ریسک و پیوست سازگاری داده‌ها',
];

export default function PdfExportModal({ open, onClose }: PdfExportModalProps) {
  const [status, setStatus] = useState<'idle' | 'loading' | 'ready' | 'error'>('idle');
  const [blobUrl, setBlobUrl] = useState<string | null>(null);
  const [fileSizeMb, setFileSizeMb] = useState<string>('1.64');
  const [downloadedOnce, setDownloadedOnce] = useState(false);
  const [copiedUrl, setCopiedUrl] = useState(false);
  const blobUrlRef = useRef<string | null>(null);

  const triggerBrowserDownload = (url: string) => {
    const a = document.createElement('a');
    a.href = url;
    a.download = PDF_FILENAME;
    a.rel = 'noopener noreferrer';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    setDownloadedOnce(true);
  };

  useEffect(() => {
    if (!open) return;

    let cancelled = false;
    setStatus('loading');
    setDownloadedOnce(false);
    setCopiedUrl(false);

    const loadPdf = async () => {
      try {
        const resolvedUrl = new URL(PDF_FILENAME, window.location.href).toString();
        const res = await fetch(resolvedUrl, { cache: 'no-cache' });
        if (!res.ok) {
          throw new Error(`HTTP ${res.status}`);
        }
        const buffer = await res.arrayBuffer();
        const blob = new Blob([buffer], { type: 'application/pdf' });
        if (cancelled) return;

        if (blobUrlRef.current) {
          URL.revokeObjectURL(blobUrlRef.current);
        }
        const nextUrl = URL.createObjectURL(blob);
        blobUrlRef.current = nextUrl;
        setBlobUrl(nextUrl);
        setFileSizeMb((blob.size / (1024 * 1024)).toFixed(2));
        setStatus('ready');
        triggerBrowserDownload(nextUrl);
      } catch {
        if (!cancelled) {
          setStatus('error');
        }
      }
    };

    void loadPdf();

    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', handleKeyDown);

    return () => {
      cancelled = true;
      window.removeEventListener('keydown', handleKeyDown);
    };
  }, [open, onClose]);

  useEffect(() => {
    return () => {
      if (blobUrlRef.current) {
        URL.revokeObjectURL(blobUrlRef.current);
        blobUrlRef.current = null;
      }
    };
  }, []);

  const handleCopyUrl = async () => {
    try {
      await navigator.clipboard.writeText(GITHUB_PDF_RAW_URL);
      setCopiedUrl(true);
      window.setTimeout(() => setCopiedUrl(false), 2000);
    } catch {
      // Clipboard may be unavailable in restricted contexts
    }
  };

  if (!open) return null;

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/55 p-4 backdrop-blur-[1px]"
      onClick={onClose}
    >
      <div
        role="dialog"
        aria-modal="true"
        aria-labelledby="pdf-export-modal-title"
        onClick={(e) => e.stopPropagation()}
        className="w-full max-w-2xl rounded-2xl border border-slate-200 bg-white shadow-2xl overflow-hidden"
      >
        {/* Modal Header */}
        <div className="flex items-center justify-between gap-3 border-b border-slate-200 px-5 py-4 bg-slate-50/80">
          <div className="flex items-center gap-3">
            <div className="h-9 w-9 rounded-lg bg-teal-700 text-white flex items-center justify-center shrink-0">
              <FileText className="h-4.5 w-4.5" />
            </div>
            <div>
              <h2 id="pdf-export-modal-title" className="text-sm font-bold text-slate-900">
                دریافت گزارش جامع PDF نرم‌افزار «زبان‌یار»
              </h2>
              <p className="text-xs text-slate-500 mt-0.5">
                ۲۸ صفحه A4 فارسی (۱۲ فصل کامل) · حجم {fileSizeMb} مگابایت
              </p>
            </div>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="بستن پنجره دریافت PDF"
            className="rounded-lg p-2 text-slate-500 hover:bg-slate-200/70 hover:text-slate-800 transition-colors"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        {/* Body */}
        <div className="p-5 space-y-5">
          {/* Primary & Fallback Download Buttons */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <button
              type="button"
              disabled={!blobUrl || status === 'loading'}
              onClick={() => blobUrl && triggerBrowserDownload(blobUrl)}
              className="inline-flex items-center justify-center gap-2 rounded-xl bg-teal-700 px-4 py-3 text-xs font-semibold text-white hover:bg-teal-800 disabled:opacity-50 transition-colors"
            >
              {status === 'loading' ? (
                <Loader2 className="h-4 w-4 animate-spin" />
              ) : downloadedOnce ? (
                <Check className="h-4 w-4" />
              ) : (
                <Download className="h-4 w-4" />
              )}
              <span>
                {downloadedOnce ? 'دانلود مجدد مستقیم فایل PDF' : 'دانلود مستقیم فایل PDF'}
              </span>
            </button>

            <a
              href={GITHUB_PDF_RAW_URL}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center justify-center gap-2 rounded-xl bg-slate-900 px-4 py-3 text-xs font-semibold text-white hover:bg-slate-800 transition-colors"
            >
              <Download className="h-4 w-4" />
              <span>دانلود مستقیم از گیت‌هاب (تب جدید)</span>
            </a>
          </div>

          {/* Sandbox Note + GitHub Online Preview Link */}
          <div className="rounded-xl border border-amber-200 bg-amber-50/60 p-3.5 text-xs text-slate-700 leading-relaxed flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
            <p>
              اگر مرورگر در محیط پیش‌نمایش دانلود خودکار را مسدود کرد، روی{' '}
              <strong className="text-slate-900">«دانلود مستقیم از گیت‌هاب»</strong> بزنید یا نسخه آنلاین را باز کنید.
            </p>
            <a
              href={GITHUB_PDF_VIEW_URL}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-1.5 rounded-lg border border-amber-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-800 hover:bg-amber-50 shrink-0 self-start sm:self-auto whitespace-nowrap"
            >
              <span>مشاهده آنلاین PDF</span>
              <ExternalLink className="h-3.5 w-3.5" />
            </a>
          </div>

          {/* Chapter Checklist */}
          <div className="rounded-xl border border-slate-200 bg-slate-50/50 p-4 space-y-2.5">
            <h3 className="text-xs font-bold text-slate-800">محتوای فایل ZabanYar_Requirements_Report.pdf:</h3>
            <ul className="space-y-1.5 text-xs text-slate-700">
              {PDF_CHAPTERS.map((chapter) => (
                <li key={chapter} className="flex items-start gap-2">
                  <Check className="h-3.5 w-3.5 text-teal-700 shrink-0 mt-0.5" />
                  <span>{chapter}</span>
                </li>
              ))}
            </ul>
          </div>

          {/* Copyable Direct URL */}
          <div className="flex items-center gap-2 rounded-lg border border-slate-200 bg-slate-50 px-3 py-2">
            <code
              dir="ltr"
              className="flex-1 text-[11px] font-mono text-slate-600 truncate text-left"
            >
              {GITHUB_PDF_RAW_URL}
            </code>
            <button
              type="button"
              onClick={handleCopyUrl}
              className="inline-flex items-center gap-1 rounded-md border border-slate-200 bg-white px-2.5 py-1 text-[11px] font-medium text-slate-700 hover:bg-slate-100 shrink-0"
            >
              {copiedUrl ? <Check className="h-3 w-3 text-teal-700" /> : <Copy className="h-3 w-3" />}
              <span>{copiedUrl ? 'کپی شد' : 'کپی لینک'}</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

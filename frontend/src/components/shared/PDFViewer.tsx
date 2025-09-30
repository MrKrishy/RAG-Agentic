interface PDFViewerProps {
  fileName: string;
}

const PDFViewer = ({ fileName }: PDFViewerProps) => {
  return <div>PDF preview placeholder for {fileName}</div>;
};

export default PDFViewer;

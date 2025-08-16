import React, { useState } from "react";

function App() {
  const [files, setFiles] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [results, setResults] = useState(null);

  // API call function to extract PDF data
  const extractPdfData = async (pdfFiles) => {
    const formData = new FormData();
    
    // Append all files to FormData
    pdfFiles.forEach((file) => {
      formData.append('files', file);
    });

    const response = await fetch('http://127.0.0.1:8002/pdf/parse-pdf', {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }

    const data = await response.json();
    return data;
  };

  const handleFileChange = (e) => {
    const selectedFiles = Array.from(e.target.files);
    setFiles(selectedFiles);
    setError(null);
  };

  const handleUpload = async () => {
    if (files.length === 0) {
      setError("Please select at least one PDF file");
      return;
    }
    setLoading(true);
    setError(null);

    try {
      const response = await extractPdfData(files);
      setResults(response);
    } catch (err) {
      setError("Failed to process PDF(s). Please try again.");
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const formatFieldName = (fieldName) => {
    return fieldName
      .split("_")
      .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
      .join(" ");
  };

  return (
    <div className="min-h-screen bg-gray-50 py-8 px-4 sm:px-6 lg:px-8">
      <div className="max-w-6xl mx-auto">
        <div className="text-center mb-10">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">
            PDF Data Extractor
          </h1>
          <p className="text-gray-600">
            Upload your insurance policy PDFs to view extracted data
          </p>
        </div>

        <div className="bg-white shadow rounded-lg p-6 mb-10">
          <div className="flex flex-col sm:flex-row gap-4 items-center">
            <label className="w-full sm:w-auto">
              <span className="sr-only">Choose PDF files</span>
              <div className="relative cursor-pointer">
                <input
                  type="file"
                  accept=".pdf"
                  multiple
                  onChange={handleFileChange}
                  className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
                  disabled={loading}
                />
                <div
                  className={`flex items-center justify-center px-4 py-2 border rounded-md shadow-sm text-sm font-medium ${
                    loading
                      ? "bg-gray-100 text-gray-400"
                      : "bg-white text-gray-700 hover:bg-gray-50"
                  } border-gray-300`}
                >
                  {files.length > 0 
                    ? `${files.length} file${files.length > 1 ? 's' : ''} selected`
                    : "Select PDF Files"}
                </div>
              </div>
            </label>

            <button
              onClick={handleUpload}
              disabled={files.length === 0 || loading}
              className={`px-4 py-2 rounded-md text-sm font-medium text-white ${
                files.length === 0 || loading
                  ? "bg-gray-400 cursor-not-allowed"
                  : "bg-blue-600 hover:bg-blue-700"
              }`}
            >
              {loading ? "Processing..." : "Upload PDFs"}
            </button>
          </div>
          
          {files.length > 0 && (
            <div className="mt-4">
              <p className="text-sm text-gray-600 mb-2">Selected files:</p>
              <div className="flex flex-wrap gap-2">
                {files.map((file, index) => (
                  <span
                    key={index}
                    className="inline-flex items-center px-2 py-1 rounded-md text-xs font-medium bg-blue-100 text-blue-800"
                  >
                    {file.name}
                  </span>
                ))}
              </div>
            </div>
          )}
          
          {error && <p className="mt-2 text-sm text-red-600">{error}</p>}
        </div>

        {results && results.success && (
          <div className="overflow-x-auto">
            {results.results.map((result, idx) => (
              <div key={idx} className="bg-white shadow rounded-lg p-6 mb-6">
                <h2 className="text-lg font-semibold mb-4">
                  Policy: {result.filename}
                </h2>
                <table className="min-w-full border-collapse border border-gray-300">
                  <thead className="bg-gray-100">
                    <tr>
                      {Object.keys(result.fields).map((key) => (
                        <th
                          key={key}
                          className="px-4 py-2 border border-gray-300 text-sm font-medium text-gray-700"
                        >
                          {formatFieldName(key)}
                        </th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    <tr>
                      {Object.entries(result.fields).map(([key, value]) => (
                        <td
                          key={key}
                          className="px-4 py-2 border border-gray-300 text-sm text-gray-900 break-words"
                        >
                          {value === "N/A" ? (
                            <span className="text-gray-400">N/A</span>
                          ) : (
                            value
                          )}
                        </td>
                      ))}
                    </tr>
                  </tbody>
                </table>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
export default App;

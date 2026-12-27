
import { useEffect, useState } from "react";
import api from "../api/axios";

const initialForm = {
  name: "",
  email: "",
  phone: "",
  address: "",
  department: "",
  summary: "",
  education: "",
  skills: "",
  projects: "",
  experience: "",
  languages: "",
};

const fields = [
  {
    name: "name",
    label: "Full Name",
    placeholder: "Enter your full name",
    required: true,
  },
  {
    name: "email",
    label: "Email Address",
    placeholder: "example@email.com",
    type: "email",
    required: true,
  },
  {
    name: "phone",
    label: "Phone Number",
    placeholder: "Enter your phone number",
  },
  {
    name: "address",
    label: "Address / Location",
    placeholder: "City, Country",
  },
  {
    name: "department",
    label: "Department / Career Title",
    placeholder: "e.g. Civil Engineering, Marketing, English",
  },
  {
    name: "summary",
    label: "Professional Summary",
    placeholder:
      "Write 2–4 lines about your background, strengths and career goals.",
    rows: 4,
  },
  {
    name: "education",
    label: "Education",
    placeholder:
      "Degree:\nDepartment:\nInstitution:\nResult / CGPA:\nPassing year:",
    required: true,
    rows: 5,
  },
  {
    name: "skills",
    label: "Skills",
    placeholder:
      "Enter your relevant skills, one per line or separated by commas.",
    required: true,
    rows: 4,
  },
  {
    name: "projects",
    label: "Projects / Academic Work (Optional)",
    placeholder:
      "Project name, your role, work performed and result.",
    rows: 4,
  },
  {
    name: "experience",
    label: "Experience / Internship (Optional)",
    placeholder:
      "Company, role, duration and responsibilities. Leave blank if you have no experience.",
    rows: 4,
  },
  {
    name: "languages",
    label: "Languages (Optional)",
    placeholder: "e.g. Bangla (Native), English (Intermediate)",
    rows: 2,
  },
];

function CVUpload() {
  const [form, setForm] = useState(initialForm);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [downloading, setDownloading] = useState(false);
  const [showPreview, setShowPreview] = useState(false);

  useEffect(() => {
    fetchCV();
  }, []);

  const fetchCV = async () => {
    try {
      const response = await api.get("cv/cvcheck/");
      const data = response.data || {};

      setForm({
        ...initialForm,
        ...Object.fromEntries(
          Object.keys(initialForm).map((key) => [
            key,
            data[key] || "",
          ])
        ),
      });
    } catch (error) {
      console.error("CV GET ERROR:", error.response?.data);
    } finally {
      setLoading(false);
    }
  };

  const handleChange = (event) => {
    const { name, value } = event.target;
    setForm((previous) => ({
      ...previous,
      [name]: value,
    }));
  };

  const generateCV = async (event) => {
    event.preventDefault();

    if (!form.name.trim() || !form.email.trim() || !form.education.trim()) {
      alert("Please enter your name, email and education.");
      return;
    }

    if (!form.skills.trim()) {
      alert("Please enter at least some relevant skills.");
      return;
    }

    try {
      setSaving(true);

      await api.put("cv/cvcheck/", form);

      setShowPreview(true);
      alert("Your CV information has been saved successfully.");
    } catch (error) {
      console.error("CV SAVE ERROR:", error.response?.data);
      alert(
        error.response?.data?.detail ||
          "Failed to save CV. Please check your information and try again."
      );
    } finally {
      setSaving(false);
    }
  };

  const downloadPDF = async () => {
    try {
      setDownloading(true);

      // Save the latest form data before generating the PDF.
      await api.put("cv/cvcheck/", form);

      const response = await api.get("cv/generate-pdf/", {
        responseType: "blob",
      });

      const url = window.URL.createObjectURL(
        new Blob([response.data], { type: "application/pdf" })
      );

      const link = document.createElement("a");
      link.href = url;
      link.download = `${form.name.trim().replace(/\s+/g, "_")}_CV.pdf`;

      document.body.appendChild(link);
      link.click();
      link.remove();

      window.setTimeout(() => window.URL.revokeObjectURL(url), 1000);
    } catch (error) {
      console.error("PDF ERROR:", error.response?.data);
      alert(
        "Failed to generate the PDF. Please check your saved CV information."
      );
    } finally {
      setDownloading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-gray-50 text-gray-600">
        Loading your CV...
      </div>
    );
  }

  const filledSections = [
    ["PROFESSIONAL SUMMARY", form.summary],
    ["EDUCATION", form.education],
    ["SKILLS", form.skills],
    ["PROJECTS / ACADEMIC WORK", form.projects],
    ["EXPERIENCE / INTERNSHIP", form.experience],
    ["LANGUAGES", form.languages],
  ].filter(([, value]) => value && value.trim());

  return (
    <div className="min-h-screen bg-slate-50 px-4 py-8 sm:px-6 lg:px-8">
      <div className="mx-auto max-w-5xl">
        <header className="mb-8">
          <p className="text-sm font-semibold uppercase tracking-widest text-blue-700">
            HireAI Career Tools
          </p>

          <h1 className="mt-2 text-3xl font-bold text-slate-900 sm:text-4xl">
            Professional CV Builder
          </h1>

          <p className="mt-3 max-w-3xl leading-7 text-slate-600">
            Create a professional CV using one consistent template for any
            department or career. Enter your own information; optional sections
            can be left blank.
          </p>
        </header>

        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-8">
          <div className="mb-7 rounded-xl border border-blue-100 bg-blue-50 p-4">
            <h2 className="font-semibold text-blue-950">
              Your information, your CV
            </h2>
            <p className="mt-1 text-sm leading-6 text-blue-800">
              Education and skills are required. Projects, experience, summary,
              phone, address, department and languages are optional. Only
              sections with information will appear in the downloaded CV.
            </p>
          </div>

          <form onSubmit={generateCV} className="space-y-6">
            {fields.map((field) => (
              <div key={field.name}>
                <label
                  htmlFor={field.name}
                  className="mb-2 block text-sm font-semibold text-slate-800"
                >
                  {field.label}
                  {field.required && (
                    <span className="ml-1 text-red-600">*</span>
                  )}
                </label>

                {field.rows ? (
                  <textarea
                    id={field.name}
                    name={field.name}
                    value={form[field.name]}
                    onChange={handleChange}
                    placeholder={field.placeholder}
                    rows={field.rows}
                    required={field.required}
                    className="w-full rounded-xl border border-slate-300 bg-white px-4 py-3 text-slate-800 outline-none transition placeholder:text-slate-400 focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
                  />
                ) : (
                  <input
                    id={field.name}
                    type={field.type || "text"}
                    name={field.name}
                    value={form[field.name]}
                    onChange={handleChange}
                    placeholder={field.placeholder}
                    required={field.required}
                    className="w-full rounded-xl border border-slate-300 bg-white px-4 py-3 text-slate-800 outline-none transition placeholder:text-slate-400 focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
                  />
                )}
              </div>
            ))}

            <div className="flex flex-col gap-3 border-t border-slate-100 pt-6 sm:flex-row">
              <button
                type="submit"
                disabled={saving}
                className="flex-1 rounded-xl bg-blue-700 px-6 py-3 font-semibold text-white transition hover:bg-blue-800 disabled:cursor-not-allowed disabled:opacity-60"
              >
                {saving ? "Saving CV..." : "Save & Preview CV"}
              </button>

              <button
                type="button"
                onClick={downloadPDF}
                disabled={downloading || saving}
                className="flex-1 rounded-xl border border-teal-700 bg-teal-600 px-6 py-3 font-semibold text-white transition hover:bg-teal-700 disabled:cursor-not-allowed disabled:opacity-60"
              >
                {downloading ? "Preparing PDF..." : "Download Professional CV"}
              </button>
            </div>
          </form>
        </div>

        {showPreview && (
          <section className="mt-10 overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
            <div className="border-b border-slate-200 bg-slate-50 px-6 py-4">
              <h2 className="text-xl font-bold text-slate-900">
                CV Preview
              </h2>
              <p className="mt-1 text-sm text-slate-600">
                This preview reflects your saved information. The downloaded
                PDF uses the same universal section structure.
              </p>
            </div>

            <div className="mx-auto max-w-3xl p-6 sm:p-10">
              <div className="border-b-2 border-blue-700 pb-5 text-center">
                <h1 className="break-words text-3xl font-bold text-slate-900">
                  {form.name}
                </h1>

                {form.department && (
                  <p className="mt-2 text-sm font-semibold text-blue-700">
                    {form.department}
                  </p>
                )}

                <p className="mt-2 break-words text-sm text-slate-600">
                  {[form.email, form.phone, form.address]
                    .filter(Boolean)
                    .join(" • ")}
                </p>
              </div>

              {filledSections.map(([title, value]) => (
                <section key={title} className="mt-7">
                  <h3 className="border-b border-slate-200 pb-2 text-base font-bold text-blue-800">
                    {title}
                  </h3>

                  <p className="mt-3 whitespace-pre-line break-words text-sm leading-7 text-slate-700">
                    {value}
                  </p>
                </section>
              ))}

              <div className="mt-8 border-t border-slate-200 pt-5 text-center">
                <button
                  type="button"
                  onClick={downloadPDF}
                  disabled={downloading || saving}
                  className="rounded-xl bg-indigo-700 px-6 py-3 font-semibold text-white transition hover:bg-indigo-800 disabled:opacity-60"
                >
                  {downloading ? "Preparing PDF..." : "Download CV as PDF"}
                </button>
              </div>
            </div>
          </section>
        )}
      </div>
    </div>
  );
}

export default CVUpload;

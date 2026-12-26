export interface Enquiry { name: string; email: string; message: string }

export async function sendEnquiry(e: Enquiry): Promise<boolean> {
  const r = await fetch("/api/enquiry", { method: "POST", body: JSON.stringify(e) });
  return r.status === 201;
}

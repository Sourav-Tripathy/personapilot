import { Layout } from "../components/Layout";
import { CreateForm } from "../components/CreateForm";

export default function SimulatePage() {
  return (
    <Layout>
      <main style={{ marginTop: 18 }}>
        <div className="card" style={{ maxWidth: 720 }}>
          <h2>Create Simulation</h2>
          <div className="muted" style={{ marginBottom: 12 }}>
            Deploy Sneha Bansal against a phone number or a URL. The live monitor updates by polling.
          </div>
          <CreateForm />
        </div>
      </main>
    </Layout>
  );
}

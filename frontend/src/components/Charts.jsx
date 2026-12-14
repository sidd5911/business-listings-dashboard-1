import {
  Bar, BarChart, CartesianGrid, Cell, LabelList, Legend, Pie, PieChart,
  ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";

const INK = "#17202A";
const MUTED = "#5B6875";
const ACCENT = "#1F6F8B";
const PIE_COLORS = ["#1F6F8B", "#E0A030", "#7FB5A3", "#B9C6CF"];

function Card({ title, note, children }) {
  return (
    <section className="card">
      <header className="card-head">
        <h2>{title}</h2>
        {note && <p>{note}</p>}
      </header>
      {children}
    </section>
  );
}

export function BarCard({ title, note, data, color = ACCENT }) {
  const height = Math.max(220, data.length * 34 + 30);
  return (
    <Card title={title} note={note}>
      <div role="img" aria-label={`${title} bar chart`}>
        <ResponsiveContainer width="100%" height={height}>
          <BarChart data={data} layout="vertical" margin={{ top: 4, right: 36, left: 0, bottom: 0 }}>
            <CartesianGrid horizontal={false} stroke="#E6EBEF" />
            <XAxis type="number" tick={{ fill: MUTED, fontSize: 12 }} axisLine={false} tickLine={false} />
            <YAxis type="category" dataKey="label" width={120} tick={{ fill: INK, fontSize: 13 }}
                   axisLine={false} tickLine={false} />
            <Tooltip cursor={{ fill: "#EEF2F5" }} formatter={(v) => [v, "Businesses"]} />
            <Bar dataKey="count" fill={color} radius={[0, 4, 4, 0]} barSize={18}>
              <LabelList dataKey="count" position="right" fill={INK} fontSize={12} />
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </Card>
  );
}

export function PieCard({ title, note, data }) {
  const total = data.reduce((s, d) => s + d.count, 0);
  return (
    <Card title={title} note={note}>
      <div role="img" aria-label={`${title} pie chart`}>
        <ResponsiveContainer width="100%" height={280}>
          <PieChart>
            <Pie data={data} dataKey="count" nameKey="label" innerRadius={62} outerRadius={100}
                 paddingAngle={2} stroke="none">
              {data.map((_, i) => <Cell key={i} fill={PIE_COLORS[i % PIE_COLORS.length]} />)}
            </Pie>
            <Tooltip formatter={(v, n) => [`${v} (${((v / total) * 100).toFixed(1)}%)`, n]} />
            <Legend verticalAlign="bottom" iconType="circle" />
          </PieChart>
        </ResponsiveContainer>
      </div>
    </Card>
  );
}

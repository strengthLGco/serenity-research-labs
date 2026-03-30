export default function TrustBar() {
  const badges = [
    {
      icon: '✓',
      label: 'Third-Party Tested',
    },
    {
      icon: '✓',
      label: '99%+ Purity',
    },
    {
      icon: '✓',
      label: 'USA Shipping',
    },
    {
      icon: '✓',
      label: 'COA With Every Order',
    },
  ];

  return (
    <div className="bg-blue-50 border-y border-blue-200 py-6">
      <div className="max-w-7xl mx-auto px-4">
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          {badges.map((badge, idx) => (
            <div key={idx} className="flex items-center justify-center gap-2 text-center">
              <div className="w-6 h-6 rounded-full bg-[#00B4D8] text-white flex items-center justify-center text-sm font-bold flex-shrink-0">
                {badge.icon}
              </div>
              <span className="text-sm font-medium text-gray-700">{badge.label}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

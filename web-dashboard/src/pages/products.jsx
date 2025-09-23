import { Card } from '../components/ui/Card.jsx';

export const Products = () => {
  const mockProducts = [
    {
      id: 1,
      name: 'Premium Cotton',
      material: 'Cotton',
      color: 'White',
      price: 250,
      image: '🧵'
    },
    {
      id: 2,
      name: 'Silk Blend',
      material: 'Silk',
      color: 'Blue',
      price: 450,
      image: '🎀'
    }
  ];

  return (
    <div>
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-gray-800">Fabric Products</h1>
        <p className="text-gray-600 mt-2">Browse our collection of premium fabrics</p>
      </div>

      <div className="grid grid-cols-3 gap-6">
        {mockProducts.map((product) => (
          <Card key={product.id}>
            <div className="text-center">
              <div className="text-6xl mb-4">{product.image}</div>
              <h3 className="text-lg font-semibold text-gray-800">{product.name}</h3>
              <p className="text-gray-600">{product.material} • {product.color}</p>
              <div className="mt-4">
                <span className="text-2xl font-bold text-blue-600">₹{product.price}</span>
                <span className="text-gray-600 ml-1">per meter</span>
              </div>
              <button className="btn btn-primary w-full mt-4">Add to Cart</button>
            </div>
          </Card>
        ))}
      </div>
    </div>
  );
};
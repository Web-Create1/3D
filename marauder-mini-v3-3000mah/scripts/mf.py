import trimesh, numpy as np, manifold3d as mf
def to_mf(m):
    return mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices,dtype=np.float32), tri_verts=np.asarray(m.faces,dtype=np.uint32)))
def from_mf(M):
    me=M.to_mesh()
    return trimesh.Trimesh(vertices=me.vert_properties[:,:3].astype(float), faces=me.tri_verts, process=True)
def box(x0,x1,y0,y1,z0,z1):
    return mf.Manifold.cube([x1-x0,y1-y0,z1-z0]).translate([x0,y0,z0])

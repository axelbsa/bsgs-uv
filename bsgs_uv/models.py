from vmath import vec2, vec3


class Material:
    def __init__(self, name, diffuse_color=None, specular_color=None, shininess=0.0):
        self.name = name
        self.diffuse_color = diffuse_color
        self.specular_color = specular_color
        self.shininess = shininess

    def __repr__(self):
        return f"Material(name={self.name}, diffuse_color={self.diffuse_color}, specular_color={self.specular_color}, shininess={self.shininess})"


class Mesh:
    def __init__(
        self,
        name,
        vertices=None,
        texture_coords=None,
        normals=None,
        faces=None,
        material=None,
    ):
        self.name = name
        self.vertices = vertices if vertices is not None else []
        self.texture_coords = texture_coords if texture_coords is not None else []
        self.normals = normals if normals is not None else []
        self.faces = faces if faces is not None else []
        self.material = material

    def add_vertex(self, vertex):
        self.vertices.append(vertex)

    def add_texture_coord(self, coord):
        self.texture_coords.append(coord)

    def add_normal(self, normal):
        self.normals.append(normal)

    def add_face(self, face):
        self.faces.append(face)

    def __repr__(self):
        return f"Mesh(name={self.name}, vertices={len(self.vertices)}, texture_coords={len(self.texture_coords)}, normals={len(self.normals)}, faces={len(self.faces)}, material={self.material})"


class Model:
    def __init__(self, name="root", meshes=None, parent=None):
        self.name = name
        self.meshes = meshes if meshes is not None else []
        self.parent = parent

    def add_mesh(self, mesh):
        self.meshes.append(mesh)

    def find_mesh_by_name(self, name):
        for mesh in self.meshes:
            if mesh.name == name:
                return mesh
        return None

    def __repr__(self):
        return (
            f"Model(name={self.name}, meshes={len(self.meshes)}, parent={self.parent})"
        )


class ModelLoader:
    @staticmethod
    def parse_mtl_file(mtl_path):
        materials = {}
        current_material = None
        with open(mtl_path, "r") as file:
            for line in file:
                parts = line.strip().split()
                if not parts:
                    continue
                if parts[0] == "newmtl":
                    material_name = parts[1]
                    materials[material_name] = Material(material_name)
                    current_material = materials[material_name]
                elif current_material and parts[0] == "Kd":
                    current_material.diffuse_color = tuple(map(float, parts[1:]))
                elif current_material and parts[0] == "Ks":
                    current_material.specular_color = tuple(map(float, parts[1:]))
                elif current_material and parts[0] == "Ns":
                    current_material.shininess = float(parts[1])
        return materials

    @staticmethod
    def parse_obj_file(obj_path, materials):
        model = Model(name="root")
        current_mesh = None
        with open(obj_path, "r") as file:
            for line in file:
                parts = line.strip().split()
                if not parts:
                    continue
                if parts[0] == "v":
                    vertex = vec3(*map(float, parts[1:]))
                    if current_mesh is not None:
                        current_mesh.add_vertex(vertex)
                elif parts[0] == "vt":
                    coord = vec2(*map(float, parts[1:]))
                    if current_mesh is not None:
                        current_mesh.add_texture_coord(coord)
                elif parts[0] == "vn":
                    normal = vec3(*map(float, parts[1:]))
                    if current_mesh is not None:
                        current_mesh.add_normal(normal)
                elif parts[0] == "f":
                    face = [tuple(map(int, index.split("/"))) for index in parts[1:]]
                    if current_mesh is not None:
                        current_mesh.add_face(face)
                elif parts[0] == "usemtl":
                    material_name = parts[1]
                    if material_name in materials:
                        if (
                            current_mesh is None
                            or current_mesh.material != materials[material_name]
                        ):
                            current_mesh = Mesh(
                                name=f"{model.name}_mesh",
                                material=materials[material_name],
                            )
                            model.add_mesh(current_mesh)
                elif parts[0] == "o":
                    # Create a new mesh for each object
                    mesh_name = parts[1]
                    current_mesh = Mesh(name=mesh_name, material=None)
                    model.add_mesh(current_mesh)
        return model


# Example usage
if __name__ == "__main__":
    mtl_path = "path/to/your/model.mtl"
    obj_path = "path/to/your/model.obj"

    materials = ModelLoader.parse_mtl_file(mtl_path)
    model = ModelLoader.parse_obj_file(obj_path, materials)

    print(model)
    for mesh in model.meshes:
        print(mesh)

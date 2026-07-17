import ezdxf

class DXFExporter:
    def export(self, filepath, lines_data):
        try:
            doc = ezdxf.new('R2010')
            msp = doc.modelspace()

            doc.layers.new(name='FEED', dxfattribs={'color': 5})
            doc.layers.new(name='RAPID', dxfattribs={'color': 1})
            doc.layers.new(name='DRILL', dxfattribs={'color': 2})

            for segment in lines_data:
                start = segment['start'] # (x, y, z)
                end = segment['end']     # (x, y, z)
                typ = segment['type']
                
                layer_name = 'FEED'
                if typ == 'G0':
                    layer_name = 'RAPID'
                elif typ == 'DRILL':
                    layer_name = 'DRILL'
                
                msp.add_line(start, end, dxfattribs={'layer': layer_name})

            doc.saveas(filepath)
            return True, "Success"
            
        except Exception as e:
            return False, str(e)
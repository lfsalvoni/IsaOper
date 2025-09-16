#!C:\perl\bin\perl.exe -w 
##############################################################################
# Nombre de la Clase: 	BD
# Ubicación:		DigikolStd
# Descripción: 		Administra las conexiones con la base de datos
# Version:		1.00
# Fecha de Release:	04 de Noviembre de 2005
# Autor:		Diego Arcusin
##############################################################################
package Std::Query;

use strict;

sub new{
	my $class = shift;
	my $conexion = shift;

	my $object = {};
		
	bless $object, $class;
	
	$object->{'CONEXION'}=$conexion;
	
	return $object;
}

sub querymultiple {
	my $object = shift;
	my $queryprep = shift;
	
	my $conexion=$object->{'CONEXION'};

	eval {
		my $sth = $conexion->prepare($queryprep);
	  	$sth->execute();
	  	
	 	$object->{'FILAS'}= $sth->fetchall_arrayref({});
	
	   	$object->{'CANTFILAS'}= $sth->rows;
	};

	$Std::Config::debugging_digikol->CheckError("Query Multiple: $queryprep",$@);

}

sub queryrecord {
	my $object = shift;
	
	my $queryprep = shift;
	
	#$Std::Config::debugging_digikol->ShowOnDebug('Consulta en queryrecord: '  . $queryprep . ' <br>');

	my $conexion=$object->{'CONEXION'};

	
	eval {
		my $sth = $conexion->prepare($queryprep);
	  	
	  	$sth->execute();
		
	  	$object->{'DATOS'}= $sth->fetchrow_hashref;  	
	};

	$Std::Config::debugging_digikol->CheckError("Query: $queryprep",$@);

	return  $object->{'DATOS'};
}

sub inittran {
	my $object = shift;	

	my $sql    = "begin tran";
	
	my $conexion=$object->{'CONEXION'};
	eval {
		my $filas = $conexion->do($sql);
	};
	$Std::Config::debugging_digikol->CheckError("Query: $sql",$@);	
}

sub committran {
	my $object = shift;	

	my $sql    = "commit tran";
	
	my $conexion=$object->{'CONEXION'};
	eval {
		my $filas = $conexion->do($sql);
	};
	$Std::Config::debugging_digikol->CheckError("Query: $sql",$@);	
}
sub rollbacktran {
	my $object = shift;	

	my $sql    = "rollback tran";
	
	my $conexion=$object->{'CONEXION'};
	eval {
		my $filas = $conexion->do($sql);
	};
	$Std::Config::debugging_digikol->CheckError("Query: $sql",$@);	
}

sub ejecutatran {
	my $object = shift;	
	my $sql = shift;
	my $errormsg = "";
	my $filas = "";
	
	my $conexion=$object->{'CONEXION'};

	eval {
		$filas = $conexion->do($sql);
	};
	$errormsg = $@;
	$Std::Config::debugging_digikol->ShowOnDebug("Cuantos registro actualiza: " . $filas);
	$Std::Config::debugging_digikol->ShowOnDebug($errormsg);
	return $errormsg ;
}

sub ejecuta {
	my $object = shift;	
	my $sql = shift;
	
	my $conexion=$object->{'CONEXION'};

	eval {
		my $filas = $conexion->do($sql);
	};

	$Std::Config::debugging_digikol->CheckError("Query: $sql",$@);
	
}

sub getfilas {
	my $object = shift;
	
	return  $object->{'FILAS'};
}

sub getdatos {
	my $object = shift;
	
	return  $object->{'DATOS'};
}

sub getcantfilas {
	my $object = shift;
	
	return  $object->{'CANTFILAS'};
}

##Funcion ejecutaReturnFilas devuelve la cantidad de filas afectadas
sub ejecutaReturnFilas {
	my $object = shift;	
	my $sql = shift;
	
	my $conexion=$object->{'CONEXION'};
	
	my $filas; 
	
	eval {
		$filas = $conexion->do($sql);
	};
	
	return $filas;
	$Std::Config::debugging_digikol->CheckError("Query: $sql",$@);
	
}

# Para generar tabla html a partir de query
sub generate_html_table {
    my ($self, $sql_query, $columnas, $width, $entries, $ordering, $id_tabla) = @_;
    
    $self->querymultiple($sql_query);
    
    $ordering = defined $ordering ? $ordering : "true";
    $width = defined $width ? $width : "100";
    $entries = defined $entries ? $entries : "20";
    $id_tabla = defined $id_tabla ? $id_tabla : "idTable";
    
    my $entries2 = $entries * 2;
    my $entries3 = $entries * 3;
    
    my $results = $self->getfilas();
    my $table_id = $id_tabla;
    my $html = "";

    if (@$results) {
        # Incluir jQuery y DataTables solo si hay resultados
        $html .= qq{
        <!-- Estilos personalizados para DataTables -->
        <style>
            div.dataTables_wrapper {
                width: $width%;
            }
            .dataTables_wrapper .dataTables_filter input,
            .dataTables_wrapper .dataTables_length select {
                font-family: Verdana, Arial, Helvetica, sans-serif;
                font-size: 10px;
                height: 16px;
                line-height: 16px;
            }
            .dataTables_wrapper .dataTables_filter label,
            .dataTables_wrapper .dataTables_length label {
                font-family: Verdana, Arial, Helvetica, sans-serif;
                font-size: 12px;
                font-weight: bold;
            }
            .dataTables_wrapper .dataTables_info {
                font-family: Verdana, Arial, Helvetica, sans-serif;
                font-size: 10px;
            }
            .dataTables_wrapper .dataTables_paginate .paginate_button {
                font-family: Verdana, Arial, Helvetica, sans-serif;
                font-size: 10px;
                padding: 2px 6px;
            }
        </style>

        <!-- Inicializar DataTables -->
        <script type="text/javascript">
        \$(document).ready(function() {
            \$('#$table_id').DataTable({
                "paging": true,
                "ordering": $ordering,
                "info": true,
                "searching": true,
                "language": {
                    "url": "//cdn.datatables.net/plug-ins/1.13.4/i18n/Spanish.json"
                },
                "lengthMenu": [ $entries, $entries2, $entries3 ],  // Opciones de "Show entries"
            });
        });
        </script>
        };
    }

    # Crear la tabla
    $html .= qq{<table id="$table_id" class="display">};

    if (!@$results) {
        # si la query viene sin resultados:
        my @default_columns = qw(a b c);  # para que no pinche pongo esto, igual si la query puede volver vacia, debo pasar $columnas
        my @cols = defined $columnas ? @$columnas : @default_columns;

        $html .= '<thead><tr>';
        foreach my $col (@cols) {
            $html .= '<th class="celdatitulotexto">' . ucfirst($col) . '</th>';
        }
        $html .= '</tr></thead>';
        $html .= '<tbody><tr><td colspan="' . scalar(@cols) . '" class="celdatextochicoresaltado">No hay resultados.</td></tr></tbody>';
    } else {
        my @cols = defined $columnas ? @$columnas : keys %{$results->[0]};

        $html .= '<thead><tr>';
        foreach my $col (@cols) {
            $html .= '<th class="celdatitulotexto">' . ucfirst($col) . '</th>';
        }
        $html .= '</tr></thead>';

        $html .= '<tbody>';
        foreach my $row (@$results) {
            $html .= '<tr>';
            foreach my $col (@cols) {
                my $value = $row->{$col} // '';
                $html .= '<td class="celdatextochicoresaltado">' . $value . '</td>';
            }
            $html .= '</tr>';
        }
        $html .= '</tbody>';
    }

    $html .= '</table>';

    return $html;
}


# Igual a la funcion generate_html_table, pero permite agregar un campo extra con links o pedazos de codigo, 
##hay que ponerlo de esta forma, en la declaracion del array campo_extra, se pueden definir key_field1, key_field2, key_field3, key_field4 y asi sucesivamente
##Ejemplo de uso:
##	my $campo_extra = {
##				column_name => 'acciones',                   # Nombre de la columna adicional
##				actions => 'El id de reca es key_field',      # Acción con placeholder 'key_field'
##				key_field1 => 'id_reca',                    # Campo de la consulta que se usará para reemplazar 'key_field1'
##				key_field2 => 'nro_ext_ope',                    # Campo de la consulta que se usará para reemplazar 'key_field2'
##				key_field3 => 'eta',                    # Campo de la consulta que se usará para reemplazar 'key_field3'
##			};
##
##			my $html_table = $query->generate_html_table_with_extra_fields($sql_query_grilla, $columnas, $width, $entries, $ordering, $id_table, $campo_extra);
## en actions, key_field va a ser reemplazo por el valor que devuelva la consulta para el campo que ponemos en key_field
sub generate_html_table_with_extra_fields {
    my ($self, $sql_query, $columnas, $width, $entries, $ordering, $id_tabla, $campo_extra) = @_;
    
    $self->querymultiple($sql_query);
    
    $ordering = defined $ordering ? $ordering : "true";
    $width = defined $width ? $width : "100";
    $entries = defined $entries ? $entries : "20";
    $id_tabla = defined $id_tabla ? $id_tabla : "idTable";
    
    my $entries2 = $entries * 2;
    my $entries3 = $entries * 3;
    
    my $results = $self->getfilas();
    my $table_id = $id_tabla;
    my $html = "";

    if (@$results) {
        $html .= qq{
        <!-- Estilos personalizados para DataTables -->
        <style>
            div.dataTables_wrapper {
                width: $width%;
            }
            .dataTables_wrapper .dataTables_filter input,
            .dataTables_wrapper .dataTables_length select {
                font-family: Verdana, Arial, Helvetica, sans-serif;
                font-size: 10px;
                height: 16px;
                line-height: 16px;
            }
            .dataTables_wrapper .dataTables_filter label,
            .dataTables_wrapper .dataTables_length label {
                font-family: Verdana, Arial, Helvetica, sans-serif;
                font-size: 12px;
                font-weight: bold;
            }
            .dataTables_wrapper .dataTables_info {
                font-family: Verdana, Arial, Helvetica, sans-serif;
                font-size: 10px;
            }
            .dataTables_wrapper .dataTables_paginate .paginate_button {
                font-family: Verdana, Arial, Helvetica, sans-serif;
                font-size: 10px;
                padding: 2px 6px;
            }
        </style>

        <!-- Inicializar DataTables -->
        <script type="text/javascript">
        \$(document).ready(function() {
            \$('#$table_id').DataTable({
                "paging": true,
                "ordering": $ordering,
                "info": true,
                "searching": true,
                "language": {
                    "url": "//cdn.datatables.net/plug-ins/1.13.4/i18n/Spanish.json"
                },
                "lengthMenu": [ $entries, $entries2, $entries3 ],  // Opciones de "Show entries"
            });
        });
        </script>
        };
    }

    # Crear la tabla
    $html .= qq{<table id="$table_id" class="display">};

    if (!@$results) {
        my @default_columns = qw(a b c);  # Columnas por defecto
        my @cols = defined $columnas ? @$columnas : @default_columns;

        $html .= '<thead><tr>';
        foreach my $col (@cols) {
            $html .= '<th class="celdatitulotexto">' . ucfirst($col) . '</th>';
        }
        # Añadir la columna extra al encabezado si está definida
        if ($campo_extra) {
            $html .= '<th class="celdatitulotexto">' . ucfirst($campo_extra->{column_name}) . '</th>';
        }
        $html .= '</tr></thead>';
        $html .= '<tbody><tr><td colspan="' . scalar(@cols) . '" class="celdatextochicoresaltado">No hay resultados.</td></tr></tbody>';
    } else {
        my @cols = defined $columnas ? @$columnas : keys %{$results->[0]};

        $html .= '<thead><tr>';
        foreach my $col (@cols) {
            $html .= '<th class="celdatitulotexto">' . ucfirst($col) . '</th>';
        }
        # Añadir la columna extra al encabezado si está definida
        if ($campo_extra) {
            $html .= '<th class="celdatitulotexto">' . ucfirst($campo_extra->{column_name}) . '</th>';
        }
        $html .= '</tr></thead>';

        $html .= '<tbody>';
        foreach my $row (@$results) {
            $html .= '<tr>';
            foreach my $col (@cols) {
                my $value = $row->{$col} // '';
                $html .= '<td class="celdatextochicoresaltado">' . $value . '</td>';
            }
            # Generar el contenido de la columna extra si está definida
            if ($campo_extra) {
                my $extra_value = $campo_extra->{actions};

                # Reemplazar múltiples key_field (hasta 15)
                for my $i (1..15) {
                    if (exists $campo_extra->{"key_field$i"}) {
                        my $key_field_name = "key_field$i";
                        my $key_field_value = $row->{$campo_extra->{$key_field_name}} // '';
                        $extra_value =~ s/\b$key_field_name\b/$key_field_value/g;
                    }
                }

                # Agregar el valor modificado a la columna extra en HTML
                $html .= '<td class="celdatextochicoresaltado">' . $extra_value . '</td>';
            }
            $html .= '</tr>';
        }
        $html .= '</tbody>';
    }

    $html .= '</table>';

    return $html;
}




1;

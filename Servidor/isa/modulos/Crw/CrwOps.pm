#!C:\perl\bin\perl.exe 
##############################################################################
# Programa Principal - Crew Off
# Release : Luciano Salvoni
##############################################################################
package Crw::CrwOps;
use strict;
use lib qw(/Servidor/isa/modulos);

use CGI;
use POSIX;
use Std::Config;
use Tango::Config;
use Std::Forms;
use Std::ComboOpciones;
use Std::ComboTabla;
use Std::Fecha;
use Std::Numero;
use Seg::Usuario;
use Seg::Mensaje;
use Seg::Permisos;
use Cmp::Config;
use Ope::Config;
use Ope::Operacion;
use Ope::Prestador;
use Ope::Certificado;
use Ope::Buque;
use Fin::MovimientoBancario;
use Fin::Config;
use Std::HTMLObject;
use Seg::ABM;
use Spreadsheet::WriteExcel;
use MIME::QuotedPrint;
use MIME::Base64;
use Crw::Config;
use Spreadsheet::XLSX;
use DateTime::Format::Excel;
use utf8;
use Encode;


my $conexionbd = Std::BD->conecto(); 
my $usuario = Seg::Usuario->new($conexionbd->conexion());
$usuario->getsesion();

my $grupo_usuario = $usuario->getGrupoUsuario(); 

sub new {
	my $class        	= shift;
	my $conexion     	= shift;
	my $id_crew_ops		= shift;	


	my $object = {};

	bless $object, $class;
	$object->setProperty( 'CONEXION', $conexion );

	return $object;
}

sub getProperty {
	my $object = shift;
	my $campo  = shift;

	return $object->{$campo};
}

sub setProperty {
	my $object = shift;
	my $campo  = shift;
	my $valor  = shift;
	$object->{$campo} = $valor;
	return $object->{$campo};
}



sub readXLSX {
	
	my $object   	 = shift;
	my $FileName 	 = shift;
	my $id_categoria = shift;
	my $id_cliente	 = shift;
	
	my $query   	 = Std::Query->new( $object->{'CONEXION'} );

	my $mensaje_error = "";

	#### query datos cargados
	my $q = "";
	$q .="SELECT count(1) as cant
	FROM nav_crw_mov_cab
	where id_categoria = '".$id_categoria."' and id_cliente = '".$id_cliente."' and id_operacion = '".$object->getProperty('id_operacion')."' ";
	 
	$Std::Config::debugging_digikol->ShowOnDebug('query datos cargados  -> ' . $q . "<br> ");            

	my $q_rec 		= $query->queryrecord($q);
	my $cant 		= $q_rec->{'cant'};

	if ($cant > 0){
		$mensaje_error .= "There is already a file uploaded for this category, client and operation. Delete the previous file in order to upload a new one. <br>"; 
		unlink($FileName);
		return $mensaje_error;
	}
	    
	
	if ($object->getProperty('ext_archivo') eq 'pdf'){
		#### Asigna el id_crw_mov
		my $q = "";
		$q .="SELECT NEXT VALUE FOR id_crw_mov as id_crw_mov ";
		my $q_rec = $query->queryrecord($q);
		my $id_crw_mov = $q_rec->{'id_crw_mov'};
	 
		my $query_tran    = Std::Query->new( $object->{'CONEXION'} );
		my $id_modelo = "";
		$mensaje_error = $object->graboCrwCabecera($id_crw_mov, $id_modelo);
		return $mensaje_error;
	}
	
	my $excel = Spreadsheet::XLSX->new($FileName);

  
	my $id_crw_mov = "";
	 

	#### query del modelo
	my $q = "";
	$q .="SELECT id_modelo, nombre_tabla, estructura_sql
	FROM nav_crw_modelos 
	where id_categoria = '".$id_categoria."' and id_cliente = '".$id_cliente."' ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('query modelo  -> ' . $q . "<br> ");            

	my $q_rec 			= $query->queryrecord($q);
	my $id_modelo 		= $q_rec->{'id_modelo'};
	my $nombre_tabla 	= $q_rec->{'nombre_tabla'};
	my $estructura_sql 	= $q_rec->{'estructura_sql'};
	my $ext_archivo 	= $q_rec->{'ext_archivo'};
	
	if (!$id_modelo){
		$mensaje_error .= "There is no structure model configured for this client and category. <br>"; 
		unlink($FileName);
		return $mensaje_error;
	}
	
    my $queryst = "";
    $queryst.="SELECT   *";
    $queryst.=" FROM  ";
    $queryst.="	nav_crw_campos";
    $queryst.="	where id_modelo  = '" .$id_modelo . "' order by orden ";


	$Std::Config::debugging_digikol->ShowOnDebug('query modelo campos  -> ' . $queryst . "<br> ");            
	my $queryret	= Std::Query->new($conexionbd->conexion());
	$queryret->querymultiple($queryst);
	
	my $arreglo			= $queryret->getfilas();
	my $cant_columnas  	= $queryret->getcantfilas();
	
	my $sheet = $excel -> {Worksheet}[0];
	
   	my $col_check = $sheet -> {MinCol};
	my $min_row = $sheet -> {MinRow};
	my $error_xls = "";  

    for (my $x=0; $x<$cant_columnas; $x++){
		
		my $cell = $sheet -> {Cells} [$min_row] [$col_check] ;
		$cell = $cell -> {Val}; 
		$cell =~ s/^\s+//; ##por si la columna del excell tiene algun espacio o caracter en blanco
		$cell =~ s/\s+$//; ##por si la columna del excell tiene algun espacio o caracter en blanco
		
		my $campo_estructura = $arreglo->[$x]{'campo_xls'};
		$campo_estructura =~ s/^\s+//; ##por si el campo de la estructura tiene algun espacio o caracter en blanco
		$campo_estructura =~ s/\s+$//; ##por si el campo de la estructura tiene algun espacio o caracter en blanco
		
		if ( $cell  ne $campo_estructura){
			
			if (!$cell){
			 $cell = 'Null';	
			}
			
			$mensaje_error .= "The structure of the xls file is incorrect. Expecting column name ".$campo_estructura." instead of ".$cell.". <br>";
		}
		$col_check++;
		
	}
	
	my $query_tran    = Std::Query->new( $object->{'CONEXION'} );
	$query_tran->inittran(); 
		
	if (!$mensaje_error){
	
		#### Asigna el id_crw_mov
		my $q = "";
		$q .="SELECT NEXT VALUE FOR id_crw_mov as id_crw_mov ";
		my $q_rec = $query->queryrecord($q);
		my $id_crw_mov = $q_rec->{'id_crw_mov'};
	 
		my $row_data = $sheet -> {MinRow} + 1;
	


		
		foreach my $row ($row_data .. $sheet -> {MaxRow}) {
			
			my $lunch;
			my $dinner;
			
			my $mensaje_concatenado = "";

		
			my $x_cl = 0;
			
			my $col = $sheet -> {MinCol};
	
					##Setear una variable antes del for de columnas en false. Tener un if dentro del false que chequee que $value tenga un valor. Si al recorrer todas las columnas la variable queda con algun tuvo algun valor, quiere decir que la fila no esta vacia y entonces sigo lo más. Si en cambio siguio vacia, no habia ninguna value en esa fila. ignoro esa fila y no guardo ese mensaje de error.
			my $tiene_datos = "";
			
			for (my $x_cl=0; $x_cl<$cant_columnas; $x_cl++){
				
				my $cell = $sheet -> {Cells} [$row] [$col];
	 
				 
				my $value = $cell -> {Val};
				##para que no genere problemas de caracteres
				$value = decode("UTF-8", $value);
				$value =~ s/\s*$//; ##por si la columna del excell tiene algun espacio o caracter en blanco
				$value =~ s/'/''/g; ##si el campo del excell tiene una comilla simple, la reemplazo por dos comillas simples para que escape en la query
				
				if ($value ne ''){
					$tiene_datos = 1;
					
					if ($arreglo->[$x_cl]{'tipo_dato'} eq "int"){
						if ($value !~ /^[+-]?\d+$/){
							$mensaje_concatenado .= "The column ".$arreglo->[$x_cl]{'campo_xls'}." in row number ".($row+1)." must be an integer instead of: ".$value." <br>";
						}
	
					}
					
					my $pattern='(0[1-9]|[12][0-9]|3[01])[- /](0[1-9]|1[012])[- /]((19|20)\d\d)';  

					if ($arreglo->[$x_cl]{'tipo_dato'} eq "date"){
						##Chequeo que la variable sea un int
						
						if ($value !~ $pattern){

							if ($value !~ /^[+-]?\d+$/){
								$mensaje_concatenado .= "The column ".$arreglo->[$x_cl]{'campo_xls'}." in row number ".($row+1)." must have dd/mm/aaaa format. <br>";
							}else{
								$value = DateTime::Format::Excel->parse_datetime($value);
								$value = $value->ymd('-');
							}
						
						}
					}
					
					if ($arreglo->[$x_cl]{'sql_origen'}){
						##Chequeo que el campo este en la sql_origen
						my $query 			= Std::Query->new($object->{'CONEXION'});
						
						my $q = $arreglo->[$x_cl]{'sql_origen'} . " '".$value."'   ";
						
						my $q_rec 	= $query->queryrecord($q);

						my $cant	= $q_rec->{'campo'};
						
						if (!$cant){
							$mensaje_concatenado .= "The column ".$arreglo->[$x_cl]{'campo_xls'}." has an invalid value in row number ".($row+1).": ".$value." <br>";
						}
					}
					
					
					if ($arreglo->[$x_cl]{'tipo_dato'} eq "time"){
						
						##Chequeo que la variable sea un float
						if ($value !~ m/^([+-]?)(?=\d|\.\d)\d*(\.\d*)?([Ee]([+-]?\d+))?$/){
							$mensaje_concatenado .= "The column ".$arreglo->[$x_cl]{'campo_xls'}." in row number ".($row+1)." must be format time (hh:mm:ss). <br>";
						}else{
							$value = DateTime::Format::Excel->parse_datetime($value);
							$value = $value->hms(':');
						}
					}
					
					if ($arreglo->[$x_cl]{'tipo_dato'} eq "decimal"){
						##Chequeo que la variable sea un float
						if ($value !~ m/^([+-]?)(?=\d|\.\d)\d*(\.\d*)?([Ee]([+-]?\d+))?$/){
							$mensaje_concatenado .= "The column ".$arreglo->[$x_cl]{'campo_xls'}." in row number ".($row+1)." must be a number. <br>";
						}
					}
					
				}elsif ($arreglo->[$x_cl]{'obligatorio'} == 1){
					if ($arreglo->[$x_cl]{'referenciatb'}){
						
						my $col_ref = $arreglo->[$x_cl]{'referenciatb'};
						
						if ($arreglo->[$x_cl]{'valor_referenciatb'} eq $object->getProperty($col_ref)){
							$mensaje_concatenado .= "The column ".$arreglo->[$x_cl]{'campo_xls'}." in row number ".($row+1)." can't be empty if column ".$arreglo->[$x_cl]{'referenciatb'} ." value is ".$arreglo->[$x_cl]{'valor_referenciatb'} ." . <br>";
						}
						
					}else{
						$mensaje_concatenado .= "The column ".$arreglo->[$x_cl]{'campo_xls'}." in row number ".($row+1)." can't be empty. <br>";
					}
				}elsif ($arreglo->[$x_cl]{'tipo_dato'} eq "decimal" or $arreglo->[$x_cl]{'tipo_dato'} eq "int"){
					$value = 0;					
				}

				
				if ($id_cliente eq $Crw::Config::rccl){ 
				
					if ($arreglo->[$x_cl]{'campo_sql'} eq 'lunch' and $value ne '' and $value ne '0'){
						$lunch = 1;
					}
					if ($arreglo->[$x_cl]{'campo_sql'} eq 'dinner'  and $value ne '' and $value ne '0'){
						$dinner = 1;
					}			
					
					if (($lunch eq '1' or $dinner  eq '1' ) and $arreglo->[$x_cl]{'campo_xls'} eq 'VOUCHER'){
						
						if ($value ne '25' and $value ne '50'){
							$mensaje_concatenado .= "The column VOUCHER in row number ".($row+1)." must have a value of '25' or '50'. <br>";
						}
					}
					
				}
	
				
				my $campo_estructura = $arreglo->[$x_cl]{'campo_sql'};
				$campo_estructura =~ s/^\s+//; ##por si el campo de la estructura tiene algun espacio o caracter en blanco
				$campo_estructura =~ s/\s+$//; ##por si el campo de la estructura tiene algun espacio o caracter en blanco
			
				$object->setProperty($campo_estructura, 	$value );
				
				$col++;
				
			} 
			
			if ($tiene_datos){
				$mensaje_error .= $mensaje_concatenado;
				if (!$mensaje_error){
					$object->graboCrw($id_modelo, $nombre_tabla, $estructura_sql, $id_crw_mov, $query_tran );
				}
			}else{
				$mensaje_concatenado = "";
			}
			
		}
		
		$mensaje_error .= $object->checkQtyPax($id_crw_mov);
		
		if ($mensaje_error){
			$query_tran->rollbacktran();
			unlink($FileName);
		}else{
			$object->graboCrwCabecera($id_crw_mov, $id_modelo);
			$query_tran->committran();
		}
		
	}
	
	return $mensaje_error;

	
}






sub graboCrw {

	my $object   			= shift;
	my $id_modelo 			= shift;
	my $nombre_tabla		= shift;
	my $estructura_sql	 	= shift;
	my $id_crw_mov 			= shift;
	my $query_tran			= shift;

	my $array_estructura = $estructura_sql;
	
	$array_estructura =~ s/"//g;##le quito las comillas a las keys del array
	my @array_estructura = split(',', $array_estructura);
	 

	#### Insert
	my $txtconsulta = "";
	$txtconsulta .= " INSERT INTO ".$nombre_tabla." (id_crw_mov, ".$estructura_sql.")";
    $txtconsulta .= " VALUES ( ";
	$txtconsulta .= "  '".$id_crw_mov."' ";
	
	my $campo = "";
	foreach $campo ( @array_estructura ) {
			$campo =~ s/^\s+//; ##por si el campo de la estructura tiene algun espacio o caracter en blanco
			$campo =~ s/\s+$//; ##por si el campo de la estructura tiene algun espacio o caracter en blanco			
			$txtconsulta .= ", '" . $object->getProperty($campo). "' ";
	}

	$txtconsulta .= "); ";
 
	$Std::Config::debugging_digikol->ShowOnDebug('Insert Crw : ' . $txtconsulta . '  <br>'); 
	
	my $txt_errores = $query_tran->ejecutatran($txtconsulta);
	

	return $txt_errores;
}



sub graboCrwOff_OLD {

	my $object   = shift;
	my $query    = Std::Query->new( $object->{'CONEXION'} );

	#### Insert
	my $txtconsulta = "";
	$txtconsulta .= " INSERT INTO nav_crw_off_immigration (c_calif, status, e_id, last_name, name, pass_number, position, department, country, g, dob, sb_number, flight, airport, f_date, f_hour, comments)"; 
    $txtconsulta .= " VALUES ( ";
	$txtconsulta .= "  '" . $object->getProperty($Crw::Config::crw_off{0}). "' ";
	$txtconsulta .= ", '" . $object->getProperty($Crw::Config::crw_off{1}). "' ";
	$txtconsulta .= ", '" . $object->getProperty($Crw::Config::crw_off{2}). "' ";
	$txtconsulta .= ", '" . $object->getProperty($Crw::Config::crw_off{3}). "' ";
	$txtconsulta .= ", '" . $object->getProperty($Crw::Config::crw_off{4}). "' ";
	$txtconsulta .= ", '" . $object->getProperty($Crw::Config::crw_off{5}). "' ";
	$txtconsulta .= ", '" . $object->getProperty($Crw::Config::crw_off{6}). "' ";
	$txtconsulta .= ", '" . $object->getProperty($Crw::Config::crw_off{7}). "' ";
	$txtconsulta .= ", '" . $object->getProperty($Crw::Config::crw_off{8}). "' ";
	$txtconsulta .= ", '" . $object->getProperty($Crw::Config::crw_off{9}). "' ";
	$txtconsulta .= ", '" . $object->getProperty($Crw::Config::crw_off{10}). "' ";
	$txtconsulta .= ", '" . $object->getProperty($Crw::Config::crw_off{11}). "' ";
	$txtconsulta .= ", '" . $object->getProperty($Crw::Config::crw_off{12}). "' ";
	$txtconsulta .= ", '" . $object->getProperty($Crw::Config::crw_off{13}). "' ";
	$txtconsulta .= ", '" . $object->getProperty($Crw::Config::crw_off{14}). "' ";
	$txtconsulta .= ", '" . $object->getProperty($Crw::Config::crw_off{15}). "' ";
	$txtconsulta .= ", '" . $object->getProperty($Crw::Config::crw_off{16}). "'); ";
 
	$Std::Config::debugging_digikol->ShowOnDebug('Insert Crw Off : ' . $txtconsulta . '  <br>'); 
	
	my $txt_errores = $query->ejecuta($txtconsulta);


	return $txt_errores;
}

##Combo categorias
sub armoComboCategorias{

	my $object			= shift;
	my $id_sucursal		= shift;

	
    my $queryst = "";
    $queryst.="SELECT   id_categoria, descripcion";
    $queryst.=" FROM  ";
    $queryst.="	nav_crw_categories";
    $queryst.="	where id_sucursal  = '" .$id_sucursal . "' ";


	$Std::Config::debugging_digikol->ShowOnDebug('Combo categorias  -> ' . $queryst . "<br> ");            
	my $queryret	= Std::Query->new($conexionbd->conexion());
	$queryret->querymultiple($queryst);
	
	my $arregloctas	= $queryret->getfilas();
	my $cantctas   	= $queryret->getcantfilas();
	
	my $combotipo= Std::ComboOpciones->new("id_categoria");
	
	$combotipo->addopcion('','Select a category');

    for (my $x_ctas=0; $x_ctas<$cantctas; $x_ctas++)
	 {
		$combotipo->addopcion($arregloctas->[$x_ctas]{'id_categoria'},$arregloctas->[$x_ctas]{'descripcion'});
	 }
  
	return $combotipo;
} 

##Combo operaciones navi    

sub armoComboOperacionesNavi{

	my $object				= shift;
	my $id_sucursal			= shift;
	my $nro_ext_operacion	= shift;

	my $fechaaux	= Std::Fecha->new();
	my $sucursal_aux= Ope::Sucursal->new($conexionbd->conexion(),$id_sucursal); 
			
	my $tabla = $sucursal_aux->getProperty('nombre_db') . "." . $sucursal_aux->getProperty('schema_db') . ".";
    my $queryst = "";
    $queryst.="SELECT o.id_operacion, nro_ext_operacion, b.nombre  buque, pu.descripcion as puerto, ".$fechaaux->getSqlServerSelect('p.fecha_entrada_real', 'fecha_entrada_real') ." ";
    $queryst.="FROM  ";
    $queryst.="	isa_operaciones_cab o ";
    $queryst.="left join isa_buques b on b.id_buque = o.id_buque	";
    $queryst.="left join (SELECT max(fecha) as fecha, id_operacion from isa_operaciones_evolucion
							group by id_operacion ) evo_max on o.id_operacion = evo_max.id_operacion	";
    $queryst.="left join isa_operaciones_evolucion evo on evo.id_operacion = evo_max.id_operacion and evo.fecha = evo_max.fecha	";	
	$queryst.="left join isa_operaciones_puertos p on o.id_operacion = p.id_operacion and parada = 1 ";
	$queryst.="left join isa_puertos pu on pu.id_puerto = p.id_puerto ";
    $queryst.="where o.id_sucursal = '7' and evo.id_estado in ('OC','SB') and b.id_buque <> '2430' ";


	$Std::Config::debugging_digikol->ShowOnDebug('Combo Operaciones -> ' . $queryst . "<br> ");            
	my $queryope	= Std::Query->new($conexionbd->conexion());
	$queryope->querymultiple($queryst);
	my $arregloope	= $queryope->getfilas();
	my $cantopes   	= $queryope->getcantfilas();
	
	my $combotipo= Std::ComboOpciones->new('ops', $nro_ext_operacion);
	
    for (my $x_ope=0; $x_ope<$cantopes; $x_ope++)
	 {
		$combotipo->addopcion($arregloope->[$x_ope]{'id_operacion'},$arregloope->[$x_ope]{'nro_ext_operacion'}  . " - " . $arregloope->[$x_ope]{'buque'}. " - " . $arregloope->[$x_ope]{'puerto'}. " - " . $arregloope->[$x_ope]{'fecha_entrada_real'});
	 }

	return $combotipo;
}




##Combo sucursales
sub armoComboSucursales{

	my $object			= shift;
	my $id_sucursal		= shift;

	
    my $queryst = "";
    $queryst.="SELECT   id_sucursal, nombre_sucursal";
    $queryst.=" FROM  ";
    $queryst.="	isa_sucursales";
    $queryst.="	where id_sucursal  = '7'  ";


	$Std::Config::debugging_digikol->ShowOnDebug('Combo sucursales  -> ' . $queryst . "<br> ");            
	my $queryret	= Std::Query->new($conexionbd->conexion());
	$queryret->querymultiple($queryst);
	
	my $arreglo	= $queryret->getfilas();
	my $cant   	= $queryret->getcantfilas();
	
	my $combotipo= Std::ComboOpciones->new('sucursal', '7');
	

    for (my $x=0; $x<$cant; $x++)
	{
		$combotipo->addopcion($arreglo->[$x]{'id_sucursal'},$arreglo->[$x]{'nombre_sucursal'});
	}
  
	return $combotipo;
}



##Obtengo los puertos de la operacion
sub getPuertosOpe{

	my $object			= shift;
	my $id_operacion	= shift;

	 
    my $queryst = "";
    $queryst.="select descripcion
	from isa_puertos p
	join isa_operaciones_puertos op on p.id_puerto = op.id_puerto
	where id_operacion = ".$id_operacion."
	order by fecha_entrada_programada";

	$Std::Config::debugging_digikol->ShowOnDebug('Combo sucursales  -> ' . $queryst . "<br> ");            
	my $queryret	= Std::Query->new($conexionbd->conexion());
	$queryret->querymultiple($queryst);
	
	my $arreglo	= $queryret->getfilas();
	my $cant   	= $queryret->getcantfilas(); 
	
	my $puertos = "";
	
	
    for (my $x=0; $x<$cant; $x++)
	{
		if ($x > 0){
			$x .= " / "
		}
		
		$puertos .= $arreglo->[$x]{'descripcion'};
		
	}
  
	return $puertos;
}

##Fechas de entrada y salida
sub getFechasInOut{

	my $object			= shift;
	my $id_operacion	= shift;

	my $fecha_entrada 	= "";
	my $fecha_salida 	= "";
	 
	my $fechaaux	= Std::Fecha->new();

    my $queryst = "";
    $queryst.="select   ".$fechaaux->getSqlServerSelect('fecha_entrada_real', 'fecha_entrada_real') .", hora_entrada_real
	from isa_operaciones_puertos 
	where id_operacion = '".$id_operacion."' and parada = (select min(parada) from isa_operaciones_puertos where id_operacion = '".$id_operacion."')
	";

	$Std::Config::debugging_digikol->ShowOnDebug('Combo sucursales  -> ' . $queryst . "<br> ");            
	my $query	= Std::Query->new($conexionbd->conexion());
	
	my $queryrec = $query->queryrecord($queryst);
	
	$fecha_entrada = $queryrec->{'fecha_entrada_real'}." ".$queryrec->{'hora_entrada_real'};

    my $queryst = "";
    $queryst.="select   ".$fechaaux->getSqlServerSelect('fecha_salida_real', 'fecha_salida_real') .", hora_salida_real
	from isa_operaciones_puertos 
	where id_operacion = '".$id_operacion."' and parada = (select max(parada) from isa_operaciones_puertos where id_operacion = '".$id_operacion."')
	";

	$Std::Config::debugging_digikol->ShowOnDebug('Combo sucursales  -> ' . $queryst . "<br> ");            
	my $query	= Std::Query->new($conexionbd->conexion());
	 
	my $queryrec = $query->queryrecord($queryst);  
	   
	$fecha_salida = $queryrec->{'fecha_salida_real'}." ".$queryrec->{'hora_salida_real'};	

	return $fecha_entrada, $fecha_salida;
}  
 
sub graboCrwCabecera {

	my $object   	= shift;
	my $id_crw_mov 	= shift;
	my $id_modelo	= shift;
	
	my $query       = Std::Query->new( $object->{'CONEXION'} );
	
	

	
	$object->setProperty('id_crw_mov',	$id_crw_mov);
	$object->setProperty('id_modelo',	$id_modelo);
	#### Insert
	my $txtconsulta = "";
	$txtconsulta .= " INSERT INTO nav_crw_mov_cab (id_crw_mov, id_modelo, id_operacion, id_cliente, id_categoria, id_archivo, observaciones,  id_usuario)"; 
    $txtconsulta .= " VALUES ( ";
	$txtconsulta .= "  '" . $object->getProperty('id_crw_mov')  . "' ";
	$txtconsulta .= ", '" . $object->getProperty('id_modelo')  	. "' ";
	$txtconsulta .= ", '" . $object->getProperty('id_operacion'). "' ";
	$txtconsulta .= ", '" . $object->getProperty('id_cliente')  . "' ";
	$txtconsulta .= ", '" . $object->getProperty('id_categoria'). "' ";
	$txtconsulta .= ", '" . $object->getProperty('id_archivo')  . "' ";
	$txtconsulta .= ", '" . $object->getProperty('observaciones'). "' ";
	$txtconsulta .= ", '".$usuario->getProperty('id_usuario')."'); ";

	$Std::Config::debugging_digikol->ShowOnDebug('Insert crew cabecera : ' . $txtconsulta . '  <br>'); 
	
	my $txt_errores = $query->ejecuta($txtconsulta);


	return $txt_errores;
}
 


##Arma la tabla de los loading files cargados
sub armoTablaArchivos()
{
	my $object		 = shift;
	my $id_operacion = shift;
			
	#=== Cargo el Array de files  
	my $query	= Std::Query->new($object->{'CONEXION'}); 
	my $stmt = "select id_crw_mov, id_modelo, id_archivo, id_operacion, c.descripcion as categoria, observaciones, fecha_creacion,  id_usuario, m.id_categoria, id_cliente, c.ext_archivo, m.cerrado, m.valorizado "
	          . "    from  nav_crw_mov_cab m  " 
	          . "    left join nav_crw_categories c on m.id_categoria = c.id_categoria "
	          . "    where m.id_operacion = '".$id_operacion."' ";

	$query->querymultiple($stmt);		
	my $arreglo		= $query->getfilas();		   
	my $cant_rec   	= $query->getcantfilas();

	$Std::Config::debugging_digikol->ShowOnDebug('query files categorias : ' . $stmt . '  <br>');                         
	
	$object->setProperty('cerrado',	  $arreglo->[0]{'cerrado'});
	$object->setProperty('valorizado',$arreglo->[0]{'valorizado'});
	
    my $listado_html	="";
	
		$listado_html .= "<table border=\"1\" width='100%' cellpadding=\"2\" cellspacing=\"0\">\n";

		#==== Header de la Columna categorie
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_categorie');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Category');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna comments
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_comments');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Comments');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la Columna date
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','tit_date');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Date');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Header de la user
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda'); 
		$tag->setproperty('name','tit_user');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','User');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Header de la Columna acciones
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','Actions');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTexto);
		$tag->setproperty('content','Actions');
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();		
		

    for (my $x_rec=0; $x_rec<$cant_rec; $x_rec++)
	 {
        $listado_html .= "<tr>\n";
					
		
		
		#==== Campo  categorie
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','categorie' . $x_rec);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content', $arreglo->[$x_rec]{'categoria'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Campo comments
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','comments' . $x_rec);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content', $arreglo->[$x_rec]{'observaciones'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		#==== Campo nro date
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','date' . $x_rec);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content', $arreglo->[$x_rec]{'fecha_creacion'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		#==== Campo nro user
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','user' . $x_rec);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content', $arreglo->[$x_rec]{'id_usuario'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos); 
		$listado_html.=$tag->gethtml();
		
		#==== Acciones
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','acciones' . $x_rec);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		$tag->setproperty('content', $object->getBotoneraArchivo($arreglo->[$x_rec]{'id_operacion'},$arreglo->[$x_rec]{'id_crw_mov'}, $arreglo->[$x_rec]{'id_modelo'}, $arreglo->[$x_rec]{'id_archivo'}, $arreglo->[$x_rec]{'id_categoria'}, $arreglo->[$x_rec]{'id_cliente'}, $arreglo->[$x_rec]{'ext_archivo'})); 
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		
	   $listado_html .= "</tr>\n";   
	 }

    if ( $cant_rec == 0 )
    {
        $listado_html .= "<tr>\n";
		$listado_html .= "<td colspan = '5'>No files uploaded</td>";
		$listado_html .= "</tr>\n";   
		$listado_html .= "<tr>\n";
		$listado_html .= "</table>\n";
	} else {	
		$listado_html .= "<tr>\n";
		$listado_html .= "</table>\n";
	}	
   
   return $listado_html;	
}



sub getBotoneraArchivo {
	my $object 			= shift;
	my $id_operacion	= shift;
	my $id_crw_mov		= shift;
	my $id_modelo		= shift;
	my $id_archivo		= shift;
	my $id_categoria	= shift;
	my $id_cliente		= shift;
	my $ext_archivo		= shift;

	my $txtbotonera="";

	my $cgiaux=$Seg::Config::cgiabmgen;
	
	$Std::Config::debugging_digikol->ShowOnDebug("En botonera <br>");
	
	### Seteo imagen para el boton Eliminar
	my $tagimgdelete	= Std::HTMLObject->new();
	$tagimgdelete->setproperty('tipo','img');
	$tagimgdelete->setproperty('name','img_delete');
	$tagimgdelete->setproperty('alt','Delete info');

	### Seteo imagen para el boton Eliminar Inhabilitado
	my $tagimgdeleteinhab	= Std::HTMLObject->new();
	$tagimgdeleteinhab->setproperty('tipo','img');
	$tagimgdeleteinhab->setproperty('name','img_delete');
	$tagimgdeleteinhab->setproperty('alt','Can\'t delete if the operation is closed');

	### Seteo imagen para el boton ver excel
	my $tagimgveradjunto 	= Std::HTMLObject->new();
	$tagimgveradjunto->setproperty('tipo','img');
	$tagimgveradjunto->setproperty('name','img_facturaasociadaOC');
	$tagimgveradjunto->setproperty('alt','Download File');
		
	my $atributos=undef;

	
	$atributos->{'height'}='25';
	$atributos->{'border'}='0';


	$tagimgdelete->setproperty('src',$Std::Theme::botoneliminar);
	$tagimgdeleteinhab->setproperty('src',$Std::Theme::botoneliminarinhab);
	$tagimgveradjunto->setproperty('src',$Std::Theme::botonfacturaasociadaOC);

	$tagimgdelete->setproperty('atributos',$atributos);
	$tagimgdeleteinhab->setproperty('atributos',$atributos);
	$tagimgveradjunto->setproperty('atributos',$atributos);
	
	$txtbotonera.="<table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
	$txtbotonera.="	<tr>\n";

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','edit');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	
	
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txtbotonera.=$tag->gethtml();



	# Armo celda parar ver el comprobante
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkveradjunto');
	
	my $atributos_link=undef; 
				

	
	my $file_name = $Crw::Config::dirarchivos. $id_archivo . "." . $ext_archivo ;
	
	
		
	$linktag->setproperty('content',$tagimgveradjunto->gethtml());
	$linktag->setproperty('href',  $file_name ) ;
		
		
	$atributos_link->{'target'}='_blank';
	
	
	my $atributos=undef; 
	$linktag->setproperty('atributos',$atributos_link);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','linkveradjunto');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	$tag->setproperty('content',$linktag->gethtml());
	$tag->setproperty('atributos',$atributos);
	$txtbotonera.=$tag->gethtml();
					
	# Armo celda de Delete
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkdelete');
	$linktag->setproperty('href', $Crw::Config::crw_importar_xlsx . '?action=delete&id_operacion='.$id_operacion.'&id_archivo='.$id_archivo.'&id_crw_mov='.$id_crw_mov.'&id_cliente='.$id_cliente.'&id_categoria='.$id_categoria.'&id_modelo='.$id_modelo.'&ext_archivo='.$ext_archivo);
	$linktag->setproperty('content',$tagimgdelete->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);


	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','linkdelete');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		if ($object->getProperty('cerrado')){
		$tag->setproperty('href', "");
		$tag->setproperty('content',$tagimgdeleteinhab->gethtml());
	}else{
		$tag->setproperty('href', $Crw::Config::crw_importar_xlsx . '?action=delete&id_operacion='.$id_operacion.'&id_archivo='.$id_archivo.'&id_crw_mov='.$id_crw_mov.'&id_cliente='.$id_cliente.'&id_categoria='.$id_categoria.'&id_modelo='.$id_modelo.'&ext_archivo='.$ext_archivo);
		$tag->setproperty('content',$linktag->gethtml());
	}
	$tag->setproperty('atributos',$atributos);
	$txtbotonera.=$tag->gethtml();
					
		

	$txtbotonera.="	</tr>\n";
	$txtbotonera.="</table>\n";


 
	return $txtbotonera;

}


sub getBotoneraExp {
	my $object 			= shift;
	my $id_operacion	= shift;
	my $id_cliente		= shift;
	my $cerrado			= shift;
	my $valorizado		= shift;

	my $txtbotonera="";

	my $cgiaux=$Seg::Config::cgiabmgen;
	
	$Std::Config::debugging_digikol->ShowOnDebug("En botonera <br>");
	
	### Seteo imagen para el boton Ver o Consultar
	my $tagimgview	= Std::HTMLObject->new();
	$tagimgview->setproperty('tipo','img');
	$tagimgview->setproperty('name','img_view');
	$tagimgview->setproperty('alt','View data');

	### Seteo imagen para el boton valorizar
	my $tagvalorizar = Std::HTMLObject->new();
	$tagvalorizar->setproperty('tipo','img');
	$tagvalorizar->setproperty('name','img_nominar');
	$tagvalorizar->setproperty('alt','Valorise');

	### Seteo imagen para el boton valorizarinhab
	my $tagvalorizarinhab = Std::HTMLObject->new();
	$tagvalorizarinhab->setproperty('tipo','img');
	$tagvalorizarinhab->setproperty('name','img_nominarinhab');
	$tagvalorizarinhab->setproperty('alt','In order to valorise this operation it must be closed.');
	
	if ($valorizado){
		$tagvalorizarinhab->setproperty('alt','This operation has already been valorised.');
	}
	
	### Seteo imagen para el boton Eliminar Inhabilitado
	my $tagimgdeleteinhab	= Std::HTMLObject->new();
	$tagimgdeleteinhab->setproperty('tipo','img');
	$tagimgdeleteinhab->setproperty('name','img_delete');
	$tagimgdeleteinhab->setproperty('alt','Can\'t delete if the operation is closed');

	### Seteo imagen para el boton ver excel
	my $tagimgveradjunto 	= Std::HTMLObject->new();
	$tagimgveradjunto->setproperty('tipo','img');
	$tagimgveradjunto->setproperty('name','img_facturaasociadaOC');
	$tagimgveradjunto->setproperty('alt','Download File');
		
	my $atributos=undef;

	
	$atributos->{'height'}='25';
	$atributos->{'border'}='0';


	$tagimgdeleteinhab->setproperty('src',$Std::Theme::botoneliminarinhab);
	$tagimgveradjunto->setproperty('src',$Std::Theme::botonfacturaasociadaOC);
	$tagvalorizar->setproperty('src',$Std::Theme::botonvalorizar);
	$tagvalorizarinhab->setproperty('src',$Std::Theme::botonvalorizarinhab);
	$tagimgview->setproperty('src',$Std::Theme::botonconsultar);

	$tagimgdeleteinhab->setproperty('atributos',$atributos);
	$tagimgveradjunto->setproperty('atributos',$atributos);
	$tagvalorizar->setproperty('atributos',$atributos);
	$tagvalorizarinhab->setproperty('atributos',$atributos);
	$tagimgview->setproperty('atributos',$atributos);

	$txtbotonera.="<table width=\"50\" border=\"0\" cellspacing=\"0\" cellpadding=\"0\" align=\"center\">\n";
	$txtbotonera.="	<tr>\n";

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','edit');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	
	
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$txtbotonera.=$tag->gethtml();
	
	my $url_view;
	
	if ($grupo_usuario eq 'admdis' or $grupo_usuario eq 'cruadm' or $grupo_usuario eq 'adm' or $grupo_usuario eq 'cruval'){
		$url_view = $Crw::Config::crw_valorisation. '?action=view&id_operacion='.$id_operacion.'&id_cliente='.$id_cliente.'&id_categoria=7';	
	}else{
		$url_view = $Crw::Config::crw_importar_xlsx . '?action=alta&ops='.$id_operacion.'&id_cliente='.$id_cliente;
	}

	# Armo celda de view
	my $linktag = Std::HTMLObject->new();
	$linktag->setproperty('tipo', 'link');
	$linktag->setproperty('name', 'linkview');
	$linktag->setproperty('href', $url_view);
	$linktag->setproperty('content',$tagimgview->gethtml());
	my $atributos=undef;
	$linktag->setproperty('atributos',$atributos);

	my $tag = Std::HTMLObject->new();
	$tag->setproperty('tipo','celda');
	$tag->setproperty('name','linkdelete');
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
	$tag->setproperty('content',$linktag->gethtml());
	$tag->setproperty('atributos',$atributos);
	$txtbotonera.=$tag->gethtml();
	
	if ($grupo_usuario eq 'admdis' or $grupo_usuario eq 'cruadm' or $grupo_usuario eq 'adm' or $grupo_usuario eq 'cruval'){

		# Armo celda de valorizar
		my $linktag = Std::HTMLObject->new();
		$linktag->setproperty('tipo', 'link');
		$linktag->setproperty('name', 'linkvalorizar');
		##$linktag->setproperty('href', $Crw::Config::crw_expenses . '?action2=valorizar&id_operacion='.$id_operacion.'&id_cliente='.$id_cliente);
		$linktag->setproperty('href', $Crw::Config::crw_expenses . '?action=cotizar&id_operacion='.$id_operacion.'&id_cliente='.$id_cliente);
		$linktag->setproperty('content',$tagvalorizar->gethtml());
		my $atributos=undef;
		$linktag->setproperty('atributos',$atributos);
	
		my $tag = Std::HTMLObject->new();
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','linkdelete');
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTexto);
		if ($cerrado and !$valorizado){
			$tag->setproperty('content',$linktag->gethtml());
		}else{
			$tag->setproperty('content',$tagvalorizarinhab->gethtml());
		}
		$tag->setproperty('atributos',$atributos);
		$txtbotonera.=$tag->gethtml();
	
	}
	$txtbotonera.="	</tr>\n";
	$txtbotonera.="</table>\n";


 
	return $txtbotonera;

}


sub borroCrwMov{ 
	my $object		= shift; 
	my $ext_archivo = shift;
	my $query = Std::Query->new($object->{'CONEXION'}); 
	
	
	#### query del modelo
	if ($ext_archivo eq 'pdf'){
		#===========================================	 
		# Borro tabla  
		#===========================================	 
		my $query_stmt   = ""; 
		$query_stmt   .= "DELETE FROM nav_crw_mov_cab  "; 
		$query_stmt   .= "  WHERE id_crw_mov = " . $object->getProperty('id_crw_mov');
		my $txt_errores = $query->ejecuta($query_stmt);

		return $txt_errores; 

	}else{
	
		my $q = "";
		$q .="SELECT id_modelo, nombre_tabla, estructura_sql
		FROM nav_crw_modelos
		where id_categoria = '".$object->getProperty('id_categoria')."' and id_cliente = '".$object->getProperty('id_cliente')."' and id_modelo = '".$object->getProperty('id_modelo')."'  ";
		
		$Std::Config::debugging_digikol->ShowOnDebug('query modelo  -> ' . $q . "<br> ");            
	
		my $q_rec 			= $query->queryrecord($q);
		my $nombre_tabla 	= $q_rec->{'nombre_tabla'};
		
		$query->inittran(); 
	
		#===========================================	 
		# Borro tabla  
		#===========================================	 
		my $query_stmt   = ""; 
		$query_stmt   .= "DELETE FROM nav_crw_mov_cab  "; 
		$query_stmt   .= "  WHERE id_crw_mov = " . $object->getProperty('id_crw_mov') ; 
	
		my $txt_errores .= $query->ejecutatran($query_stmt);
	
		my $query_stmt   = ""; 
		$query_stmt   .= "DELETE FROM ".$nombre_tabla."  "; 
		$query_stmt   .= "  WHERE id_crw_mov = " . $object->getProperty('id_crw_mov') ; 
	
		my $txt_errores .= $query->ejecutatran($query_stmt);	
		
		
		if ($txt_errores){
			$query->rollbacktran();
		}else{
			$query->committran(); 
		}
	
		return $txt_errores; 
	}
}


sub getExtArchivo{

	my $object			= shift;
	my $id_categoria	= shift;
	my $query = Std::Query->new($object->{'CONEXION'}); 

	#### query categoria
	my $q = "";
	$q .="SELECT ext_archivo
	FROM nav_crw_categories 
	where id_categoria = '".$id_categoria."'  ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('query categoria  -> ' . $q . "<br> ");            

	my $q_rec 			= $query->queryrecord($q);
	my $ext_archivo 	= $q_rec->{'ext_archivo'};
	   
	$ext_archivo = $q_rec->{'ext_archivo'};	

	return $ext_archivo;
}  

sub getTarifario{

	my $object			= shift;
	my $fecha_salida	= shift;
	my $id_cliente		= shift;


	my $query = Std::Query->new($object->{'CONEXION'}); 

	#### query categoria
	my $q = "";
	$q .="SELECT t.id_temporada 
	FROM nav_tarifaVenta_cab t
	JOIN nav_seasons s on t.id_temporada = s.id_season and ('".$fecha_salida."' BETWEEN s.date_from AND s.date_to)
	where cod_client = '".$id_cliente."'  ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('query categoria  -> ' . $q . "<br> ");            

	my $q_rec 		= $query->queryrecord($q);
	my $tarifario 	= $q_rec->{'id_temporada'};
	   
	return $tarifario;
}  

sub valorizar{
	
	my $object			= shift;
	my $id_operacion	= shift;
	my $id_cliente		= shift;
	my $cotizacion		= shift;
	my $query = Std::Query->new($object->{'CONEXION'}); 

	my $mensaje = "";
	
	my $operacionaux = Ope::Operacion->new($conexionbd->conexion(), $id_operacion);

	my $fecha_salida = $operacionaux->getFechaPartida();

	my $q = "";
	$q .=" 	select id_season
			FROM nav_seasons
			where '".$fecha_salida."' BETWEEN date_from AND date_to
		";
	
	$Std::Config::debugging_digikol->ShowOnDebug('query trf routes trips : ' . $q . '  <br>'); 

	
	my $q_rec 	= $query->queryrecord($q);
	
	my $id_season		= $q_rec->{'id_season'};	
	
	$object->setProperty('id_season'  , $id_season);

	my $q = "";
	$q .="SELECT c.id_crw_mov, c.id_categoria, m.nombre_tabla
	FROM nav_crw_mov_cab c 
	join nav_crw_modelos m on c.id_modelo = m.id_modelo
	where id_operacion = '".$id_operacion."' 
	--and c.id_cliente = '".$id_cliente."'  ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('query movs  -> ' . $q . "<br> ");            

	$query->querymultiple($q);
	
	my $arreglo	= $query->getfilas();
	my $cant  	= $query->getcantfilas();
	
	my $query_tran    = Std::Query->new( $object->{'CONEXION'} );
	$query_tran->inittran(); 
	   
    for (my $x=0; $x<$cant; $x++){
		
		##immigration off 
		if ($arreglo->[$x]{'id_categoria'} eq '1'){
			 
			$mensaje .= $object->calculoImmOff($arreglo->[$x]{'id_crw_mov'},$arreglo->[$x]{'nombre_tabla'},$query_tran,$id_cliente, $arreglo->[$x]{'id_categoria'}, $id_operacion );
			
			$mensaje .= $object->calculoCrwRates($arreglo->[$x]{'nombre_tabla'},$query_tran,$id_cliente, $id_operacion );

		}
		##immigration on
		if ($arreglo->[$x]{'id_categoria'} eq '2'){
			
			$mensaje .= $object->calculoImmOn($arreglo->[$x]{'id_crw_mov'},$arreglo->[$x]{'nombre_tabla'},$query_tran,$id_cliente, $arreglo->[$x]{'id_categoria'}, $id_operacion );
			
			$mensaje .= $object->calculoCrwRates($arreglo->[$x]{'nombre_tabla'},$query_tran,$id_cliente, $id_operacion );
			
		}
		##visa
		if ($arreglo->[$x]{'id_categoria'} eq '3'){
			
			$mensaje .= $object->calculoVisa($arreglo->[$x]{'id_crw_mov'},$arreglo->[$x]{'nombre_tabla'},$query_tran,$id_cliente, $arreglo->[$x]{'id_categoria'}, $id_operacion );
			
		}
		##transportation
		if ($arreglo->[$x]{'id_categoria'} eq '4' or $arreglo->[$x]{'id_categoria'} eq '5'){
			
			$mensaje .= $object->calculoTrf($arreglo->[$x]{'id_crw_mov'},$arreglo->[$x]{'nombre_tabla'},$query_tran,$id_cliente, $arreglo->[$x]{'id_categoria'}, $id_operacion );
			
			if (($id_cliente eq $Crw::Config::rccl or $id_cliente eq $Crw::Config::nclh or $id_cliente eq $Crw::Config::ssea) and $arreglo->[$x]{'id_categoria'} = $Crw::Config::cat_trf_off){
				$object->calculoErrandUpon($arreglo->[$x]{'id_crw_mov'},$query_tran,$id_cliente,$id_operacion);
			}	
			
		}	
		##hotel
		if ($arreglo->[$x]{'id_categoria'} eq '6' or $arreglo->[$x]{'id_categoria'} eq '7'){
			
			$mensaje .= $object->calculoHotel($arreglo->[$x]{'id_crw_mov'},$arreglo->[$x]{'nombre_tabla'},$query_tran,$id_cliente, $arreglo->[$x]{'id_categoria'}, $id_operacion );
			
		}			 
		 
		
		if (!$mensaje){
			$object->updateCotizacion($id_operacion,$query_tran,$cotizacion);
			$object->updateCrwCabecera($arreglo->[$x]{'id_crw_mov'},$query_tran);
		}
		 
	}
	

	if ($mensaje){
		$query_tran->rollbacktran();
	}else{
		$query_tran->committran();
	}	
	
	return $mensaje;
}

sub calculoImmOn{
	
	my $object			= shift;
	my $id_crw_mov		= shift;
	my $nombre_tabla	= shift;
	my $query_tran		= shift;
	my $id_cliente		= shift;
	my $id_categoria	= shift;
	my $id_operacion	= shift;

	my $query = Std::Query->new($object->{'CONEXION'}); 

	my $mensaje = "";
	
	$object->setProperty('imm_remark'	  , $object->getMontoItem($Crw::Config::imm_remark,$id_cliente,$id_categoria,$id_operacion));
	$object->setProperty('imm_non_restric', $object->getMontoItem($Crw::Config::imm_non_restric,$id_cliente,$id_categoria,$id_operacion));
	
	my $q = "";
	$q .="SELECT i.id, country, p.visa, status
	FROM ".$nombre_tabla." i
	LEFT JOIN nav_paises p on country = p.pais_es
	where id_crw_mov = '".$id_crw_mov."'  ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('query movs  -> ' . $q . "<br> ");            

	$query->querymultiple($q);
	
	my $arreglo	= $query->getfilas();
	my $cant  	= $query->getcantfilas();

    for (my $x=0; $x<$cant; $x++){
		
		if ($arreglo->[$x]{'status'} eq 'CREW' and $arreglo->[$x]{'country'} ne 'ARGENTINA' ){
			$mensaje .= $object->updateImmOn($arreglo->[$x]{'id'},$arreglo->[$x]{'visa'},$nombre_tabla,$query_tran,$arreglo->[$x]{'country'});
		}
		 
	}	
	
	
	return $mensaje;
	
}

sub calculoImmOff{
	
	my $object			= shift;
	my $id_crw_mov		= shift;
	my $nombre_tabla	= shift;
	my $query_tran		= shift;
	my $id_cliente		= shift;
	my $id_categoria	= shift;
	my $id_operacion	= shift;

	my $query = Std::Query->new($object->{'CONEXION'}); 

	my $mensaje = "";
	
	$object->setProperty('imm_remark',	$object->getMontoItem($Crw::Config::imm_remark,$id_cliente,$id_categoria,$id_operacion));
	
	$object->setProperty('imm_ctt', 	$object->getMontoItem($Crw::Config::imm_ctt,$id_cliente,$id_categoria,$id_operacion));
	
	if ($id_cliente ne $Crw::Config::rccl and $id_cliente ne $Crw::Config::nclh){
		$object->setProperty('imm_errand', 	$object->getMontoItem($Crw::Config::imm_errand,$id_cliente,$id_categoria,$id_operacion));
	}
	
	my $q = "";
	$q .="SELECT i.id, status, cc_calif, country
	FROM ".$nombre_tabla." i
	where id_crw_mov = '".$id_crw_mov."'  ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('query movs  -> ' . $q . "<br> ");            

	$query->querymultiple($q);
	
	my $arreglo	= $query->getfilas();
	my $cant  	= $query->getcantfilas();

    for (my $x=0; $x<$cant; $x++){
		
		if ($arreglo->[$x]{'status'} eq 'CREW' and $arreglo->[$x]{'country'} ne 'ARGENTINA' ){
			$mensaje .= $object->updateImmOff($arreglo->[$x]{'id'},$arreglo->[$x]{'cc_calif'},$nombre_tabla,$query_tran,$id_cliente);
		}
		 
	}	
	
	
	return $mensaje;
	
}

sub calculoVisa {
	
	my $object			= shift;
	my $id_crw_mov		= shift;
	my $nombre_tabla	= shift;
	my $query_tran		= shift;
	my $id_cliente		= shift;
	my $id_categoria	= shift;
	my $id_operacion	= shift;

	my $query = Std::Query->new($object->{'CONEXION'}); 

	my $mensaje = "";
	
	my $q = "";
	$q .="SELECT id
	FROM ".$nombre_tabla." v
	where id_crw_mov = '".$id_crw_mov."'  ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('query movs  -> ' . $q . "<br> ");            

	$query->querymultiple($q);
	
	my $arreglo	= $query->getfilas();
	my $cant  	= $query->getcantfilas();

    for (my $x=0; $x<$cant; $x++){
		
		my $item_visa = $object->getMontoItem($Crw::Config::visa,$id_cliente,$id_categoria,$id_operacion,'','');
		
		$object->setProperty('item_visa', $item_visa);
		
		if ($arreglo->[$x]{'status'} ne 'CASH PAYMENT'){
			$mensaje .= $object->updateVisa($arreglo->[$x]{'id'},$nombre_tabla,$query_tran);
		}  
	}	
	
	
	return $mensaje;
	
}


sub calculoCrwRates {
	
	my $object			= shift;
	my $nombre_tabla	= shift;
	my $query_tran		= shift;
	my $id_cliente		= shift;
	my $id_operacion	= shift;

	my $query = Std::Query->new($object->{'CONEXION'}); 

	my $mensaje = "";
	
	(my $arreglo_id_crew_mov, my $cant_id_crw_mov) = $object->getIdCrwMovsImm($id_operacion);

	my $id_crw_movs = '';
	
	for (my $x=0; $x<$cant_id_crw_mov; $x++){
		if ($x >0){
			$id_crw_movs .= ','
		}
		$id_crw_movs .= $arreglo_id_crew_mov->[$x]{'id_crw_mov'};
	}
	
	
	
	my $q = "";
	$q .="SELECT id, status, ROW_NUMBER() OVER(ORDER BY id) as rango
	FROM ".$nombre_tabla." v
	where id_crw_mov in (".$id_crw_movs.") and status = 'CREW'
	order by id
	";
	
	$Std::Config::debugging_digikol->ShowOnDebug('query movs  -> ' . $q . "<br> ");            

	$query->querymultiple($q);
	
	my $arreglo	= $query->getfilas();
	my $cant  	= $query->getcantfilas();
	my $crw_rate;
	
	if ($id_cliente eq '6'){
		$crw_rate = $object->getMontoItem($Crw::Config::crw_fee,$id_cliente,'crw_rate',$id_operacion,'', $cant);
	}

    for (my $x=0; $x<$cant; $x++){
		
		if ($id_cliente ne '6'){
			$crw_rate = $object->getMontoItem($Crw::Config::crw_fee,$id_cliente,'crw_rate',$id_operacion,'', $arreglo->[$x]{'rango'});
		}
		
		$object->setProperty('crw_rate', $crw_rate);

		if ($arreglo->[$x]{'status'} eq 'CREW'){
			$mensaje .= $object->updateCrwRate($arreglo->[$x]{'id'},$nombre_tabla,$query_tran);
		}
	}	
	
	
	return $mensaje;
	
}

sub calculoTrf {
	
	my $object			= shift;
	my $id_crw_mov		= shift;
	my $nombre_tabla	= shift;
	my $query_tran		= shift;
	my $id_cliente		= shift;
	my $id_categoria	= shift;
	my $id_operacion	= shift;

	my $query = Std::Query->new($object->{'CONEXION'}); 

	my $mensaje = "";
	
	my $q = "";
	$q .="SELECT i.id, status, trip_number, route, port, delay
	FROM ".$nombre_tabla." i
	where id_crw_mov = '".$id_crw_mov."'  ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('query movs  -> ' . $q . "<br> ");            

	$query->querymultiple($q);
	
	my $arreglo	= $query->getfilas();
	my $cant  	= $query->getcantfilas();

    for (my $x=0; $x<$cant; $x++){
		 
		if ($arreglo->[$x]{'trip_number'}){ 
			
			if ($arreglo->[$x]{'status'} ne 'CASH PAYMENT'){
			
				(my $id_route, my $cant_passengers) = $object->getRoutesPassangers($arreglo->[$x]{'trip_number'}, $nombre_tabla, $id_crw_mov);
				
				##if (!$id_route or !$cant_passengers){
				##	$mensaje .= "There is no item value for route: \"".$arreglo->[$x]{'route'}."\" on port: ".$arreglo->[$x]{'port'}." <br> ";
				##}
				
				if (!$mensaje and $id_route and $cant_passengers){
					
						my $item_trf = $object->getMontoItem($Crw::Config::transportation,$id_cliente,$id_categoria,$id_operacion,$id_route,$cant_passengers,'',$arreglo->[$x]{'port'});
		
						my $delay_trf = $object->getMontoItem($Crw::Config::trf_delay,$id_cliente,$id_categoria,$id_operacion,'',$cant_passengers,'',$arreglo->[$x]{'port'});
		
						$delay_trf = $arreglo->[$x]{'delay'} * $delay_trf;
						
						##Para el puerto ushuaia cambia la lógica
						if ($arreglo->[$x]{'port'} eq 'USH'){
							##Si son mas de 3 pasajeros, se toma la tarifa de la route extra fee +3 pax y se le suma a la tarifa original por cada pasajero extra a partir del tercer pasajero
							if ($cant_passengers > 3){
								my $extra_pax = $cant_passengers - 3;
								my $route_extra_pax = $Crw::Config::trf_xtr_pax;
								my $extra_fee =  $object->getMontoItem($Crw::Config::transportation,$id_cliente,$id_categoria,$id_operacion,$route_extra_pax,$cant_passengers,'',$arreglo->[$x]{'port'});
								$extra_fee  = $extra_fee * $extra_pax;
								$item_trf	= $item_trf + $extra_fee;
							}
							$item_trf 	= $item_trf / $cant_passengers;
						}else{
							if ($cant_passengers < 3){
								$item_trf 	= $item_trf / $cant_passengers;
								$delay_trf 	= $delay_trf / $cant_passengers;
							}
						}
						my $value = $item_trf + $delay_trf;
						
						
						$object->setProperty('item_trf', $value);
						$object->setProperty('item_route', $item_trf);
						$object->setProperty('item_delay', $delay_trf);
						$mensaje .= $object->updateTrf($arreglo->[$x]{'id'},$nombre_tabla,$query_tran);
					
				}
			}
		} 
		  
	}	
	
	
	return $mensaje;
	
}

sub calculoErrandUpon {
	
	my $object			= shift;
	my $id_crw_mov		= shift;
	my $query_tran		= shift;
	my $id_cliente		= shift;
	my $id_operacion	= shift;

	my $query = Std::Query->new($object->{'CONEXION'}); 

	my $mensaje = "";
	
	##traigo el id_crw_mov de la categoria imm_off
	my $query = Std::Query->new($object->{'CONEXION'});
	my $queryst="";
	$queryst.=" SELECT id_crw_mov 
				FROM nav_crw_mov_cab 
				where id_operacion =  '".$id_operacion."' and id_categoria = '".$Crw::Config::cat_imm_off."'
				";
	
	$query->querymultiple($queryst);

	my $q_rec 			= $query->queryrecord($queryst);
	my $id_crw_mov_imm 	= $q_rec->{'id_crw_mov'};
	
	my $criterio_join;
	
	if ($id_cliente eq $Crw::Config::rccl or $id_cliente eq $Crw::Config::ssea){
		$criterio_join = 'a.e_id = b.e_id';
	}else{
		$criterio_join = 'a.name = b.name and a.last_name = b.last_name';
	}
	##Traigo todas las fechas y su cantidad de pasajeros (me quedo con la fecha maxima de cada pasajero) y las recorro 
	my $q = "";
	$q .="	SELECT fecha, count(fecha) as pasajeros
			FROM 
			(
				select max(fecha) as fecha, name, last_name, e_id
				from nav_crw_trf
				where id_crw_mov = '".$id_crw_mov."' and status = 'CREW'
				group by name, last_name, e_id
		
			) a
			JOIN
			(
				select e_id, name, last_name
				from nav_crw_immigration
				where id_crw_mov = '".$id_crw_mov_imm."' and status = 'CREW' and cc_calif <> 'SI, SELF PAID'
				group by e_id, name, last_name
			) b
			on ".$criterio_join."
			group by fecha
			order by fecha;
	";
	
	
	$Std::Config::debugging_digikol->ShowOnDebug('query fechas  -> ' . $q . "<br> ");

	$query->querymultiple($q);
	
	my $arreglo	= $query->getfilas();
	my $cant  	= $query->getcantfilas();


	
	##Recorro las fechas
	for (my $x=0; $x<$cant; $x++){
		
		##me traigo para la fecha que estoy recorriendo el los pasajeros
		my $q = "";
		$q .="	select a.fecha, a.name, a.last_name, a.e_id 
				from (select max(fecha) as fecha, name, last_name, e_id
					from nav_crw_trf
					where id_crw_mov = '".$id_crw_mov."'  and status = 'CREW'
					group by name, last_name, e_id
					) a
					JOIN
					(
						select e_id, name, last_name
						from nav_crw_immigration
						where id_crw_mov = '".$id_crw_mov_imm."' and status = 'CREW' and cc_calif <> 'SI, SELF PAID'
						group by e_id, name, last_name
					) b
					on ".$criterio_join."
					where a.fecha = '".$arreglo->[$x]{'fecha'}."'
					order by fecha 
		";
		
		$Std::Config::debugging_digikol->ShowOnDebug('query fecha pasajero  -> ' . $q . "<br> ");            
		$query->querymultiple($q);
		
		my $arreglo_data	= $query->getfilas();
		my $cant_data  		= $query->getcantfilas();	
		
		my $pasajeros	 = $arreglo->[$x]{'pasajeros'};
		
		my $divisor;
		my $ultimo_por_nueve;
		
		if ($pasajeros > 9){	
			##divido para obtener el numero entero de la cantidad de bloques de pasajeros que deben dividir la tarifa por 9
			my $multiplicador = int($pasajeros / 9);

			##Obtengo el ultimo pasajero que debe tener la tarifa dividida por 9
			$ultimo_por_nueve = 9 * $multiplicador;

			##Obtengo el divisor de tarifa del ultimo bloque de pasajeros
			$divisor = $pasajeros - $ultimo_por_nueve;
			
			if ($divisor eq '0'){
				$divisor = 9;
			}

		}else{
			$divisor = $pasajeros;
			$ultimo_por_nueve = 0;
		}
		
		my $tarifa_ruta = $object->getTarifaErrand($id_cliente); 
		
		my $tarifa_por_nueve  = $tarifa_ruta / 9;
		my $tarifa_ult_bloque = $tarifa_ruta / $divisor;
		
		##Recorro los pasajeros y les actualizo con el valor segun corresponda
		my $nro_pasajero = 1;
		
		for (my $x_row=0; $x_row<$cant_data; $x_row++){
			
			my $importe; 

			if ($nro_pasajero > $ultimo_por_nueve or $ultimo_por_nueve eq '0'){
				$importe = $tarifa_ult_bloque;
			}else{
				$importe = $tarifa_por_nueve;
			}

			$nro_pasajero++;
			$object->updateErrandUpon($importe,$arreglo_data->[$x_row]{'name'},$arreglo_data->[$x_row]{'last_name'},$arreglo_data->[$x_row]{'e_id'},$id_cliente,$id_crw_mov_imm,$query_tran)
			
		}
		 
		  
	}	
	
	
	return $mensaje;
	
}

sub updateErrandUpon{
	
	my $object			= shift;
	my $importe			= shift;
	my $name			= shift;
	my $last_name		= shift;
	my $e_id			= shift;
	my $id_cliente		= shift;
	my $id_crw_mov		= shift;
	my $query_tran		= shift;
	
	my $criterio_where;
	
	if ($id_cliente eq $Crw::Config::rccl or $id_cliente eq $Crw::Config::ssea){
		$criterio_where = " e_id = '".$e_id."'  " ;
	}else{
		$criterio_where = " name = '".$name."' and last_name = '".$last_name."'  " ;
	}
	
	my $txtconsulta  = "UPDATE nav_crw_immigration ";
	$txtconsulta .= " SET monto_errand_upon = '".$importe."'  ";
	$txtconsulta .= " WHERE ".$criterio_where."  and id_crw_mov = '".$id_crw_mov."' " ;
  
	$Std::Config::debugging_digikol->ShowOnDebug('update errand_upon : ' . $txtconsulta . '  <br>'); 
	
	my $mensaje = $query_tran->ejecutatran($txtconsulta);
	
	return $mensaje;

}

sub calculoHotel {
	
	my $object			= shift;
	my $id_crw_mov		= shift;
	my $nombre_tabla	= shift;
	my $query_tran		= shift;
	my $id_cliente		= shift;
	my $id_categoria	= shift;
	my $id_operacion	= shift;

	my $query = Std::Query->new($object->{'CONEXION'}); 

	my $mensaje = "";
	
	my $q = "";
	$q .="SELECT i.id, last_name, status, room_size, room_number, voucher, port, lunch, dinner, DATEDIFF(DAY, entrada, salida) as nights
	FROM ".$nombre_tabla." i
	where id_crw_mov = '".$id_crw_mov."'  ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('query hotel  -> ' . $q . "<br> ");            

	$query->querymultiple($q);
	
	my $arreglo	= $query->getfilas();
	my $cant  	= $query->getcantfilas();

    for (my $x=0; $x<$cant; $x++){
		
		if ($arreglo->[$x]{'status'} ne 'CASH PAYMENT'){
		
			if (!$arreglo->[$x]{'room_size'}){
				$mensaje .= "There is no room size specified for passenger: \"".$arreglo->[$x]{'last_name'}."\"<br> ";
				return $mensaje;	 
			}
			if (!$arreglo->[$x]{'port'}){
				$mensaje .= "There is no port specified for passenger: \"".$arreglo->[$x]{'last_name'}."\"<br> ";
				return $mensaje;	 
			}
	
			my $cant_guests = $object->getCantGuests($arreglo->[$x]{'room_number'}, $nombre_tabla, $id_crw_mov);
	
			
			my $hotel = $object->getMontoItem($Crw::Config::room,$id_cliente,$id_categoria,$id_operacion,'','',$arreglo->[$x]{'room_size'}, $arreglo->[$x]{'port'}, $arreglo->[$x]{'voucher'});
			
			my $meal = $object->getMontoItem($Crw::Config::meal,$id_cliente,$id_categoria,$id_operacion,'','',$arreglo->[$x]{'room_size'}, $arreglo->[$x]{'port'}, $arreglo->[$x]{'voucher'});
			
			my $cant_meals = $arreglo->[$x]{'dinner'} + $arreglo->[$x]{'lunch'};
			
			$hotel = $hotel / $cant_guests;
			
			
			$meal = $meal * $cant_meals;
			$hotel = $hotel * $arreglo->[$x]{'nights'};
			
			$object->setProperty('hotel', $hotel);
			$object->setProperty('meal', $meal);
		
			$mensaje .= $object->updateHotel($arreglo->[$x]{'id'},$nombre_tabla,$query_tran);
		}
		  
	}	
	
	
	return $mensaje;
	
}

sub getRoutesPassangers{
	my $object			= shift;
	my $trip			= shift;
	my $nombre_tabla	= shift;
	my $id_crw_mov		= shift;
	my $query 			= Std::Query->new($object->{'CONEXION'});
	
	my $q = "";
	$q .=" select id_route, count(id) as cant_passengers

	FROM ".$nombre_tabla." t
	JOIN nav_transportation_routes r on r.cod_route = t.route and CONCAT('AR', t.port)  = r.id_puerto

	where trip_number = '".$trip."' and id_crw_mov = '".$id_crw_mov."'
	group by id_route ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('query trf routes trips : ' . $q . '  <br>'); 

	
	my $q_rec 	= $query->queryrecord($q);
	
	my $id_route		= $q_rec->{'id_route'};	
	my $cant_passengers	= $q_rec->{'cant_passengers'};	
 
	return $id_route, $cant_passengers;
}

sub getCantGuests{
	my $object			= shift;
	my $room_number		= shift;
	my $nombre_tabla	= shift;
	my $id_crw_mov		= shift;
	my $query 			= Std::Query->new($object->{'CONEXION'});
	
	my $q = "";
	$q .=" select  count(id) as cant_guests

	FROM ".$nombre_tabla." t
	where room_number = '".$room_number."' and id_crw_mov = '".$id_crw_mov."'
	group by room_number ";
	
	$Std::Config::debugging_digikol->ShowOnDebug('query trf routes trips : ' . $q . '  <br>'); 

	
	my $q_rec 	= $query->queryrecord($q);
	
	my $cant_guests	= $q_rec->{'cant_guests'};	
 
	return $cant_guests;
}

sub updateImmOn{
	
	my $object			= shift;
	my $id				= shift;
	my $visa			= shift;
	my $nombre_tabla	= shift;
	my $query_tran		= shift;
	my $country			= shift;

	my $mensaje 	= "";
	my $monto 		= 0;
	my $monto_usd 	= 0;
	
	$monto_usd = $object->getProperty('imm_remark');

	if 	 	($visa eq '0'){
		$monto_usd += $object->getProperty('imm_non_restric');
	}elsif 	($visa eq '1'){
		$monto_usd = $monto_usd;
	}else{
		$mensaje = "The system couldn't find the type of visa restriction for the country: ".$country." <br>";
		return $mensaje;
	}
	
	my $txtconsulta  = "UPDATE ".$nombre_tabla." ";
	$txtconsulta .= " SET monto	= '" . $monto . "', monto_usd = '" . $monto_usd . "'  ";
	$txtconsulta .= " WHERE id 	= " . $id;
 
	$Std::Config::debugging_digikol->ShowOnDebug('update monto valor : ' . $txtconsulta . '  <br>'); 
	
	my $mensaje = $query_tran->ejecutatran($txtconsulta);
	
	return $mensaje;

}


sub updateImmOff{
	
	my $object			= shift;
	my $id				= shift;
	my $cc_calif		= shift;
	my $nombre_tabla	= shift;
	my $query_tran		= shift;
	my $id_cliente		= shift;

	my $mensaje 	= "";
	my $monto 		= 0;
	my $monto_usd 	= 0; 
	my $monto_errand_upon = 0;
	my $where_errand_upon;
	
	$monto_usd += $object->getProperty('imm_remark');
	
	if ($cc_calif eq 'SI, SHIP ACC' or $cc_calif eq 'SI, SELF PAID'){
		if ($cc_calif eq 'SI, SHIP ACC'){
			$monto += $object->getProperty('imm_ctt');
		}else{
			$monto = 0;
			$monto_usd = 0;
		}
	}else{
		if ($id_cliente ne $Crw::Config::rccl and $id_cliente ne $Crw::Config::nclh){
			$monto_errand_upon = $object->getProperty('imm_errand');
			$where_errand_upon = ", monto_errand_upon = '".$monto_errand_upon."' ";
		}
	}

	
	
	my $txtconsulta  = "UPDATE ".$nombre_tabla." ";
	$txtconsulta .= " SET monto	= '" . $monto . "', monto_usd = '" . $monto_usd . "' ".$where_errand_upon." ";
	$txtconsulta .= " WHERE id 	= " . $id;
  
	$Std::Config::debugging_digikol->ShowOnDebug('update monto valor : ' . $txtconsulta . '  <br>'); 
	
	my $mensaje = $query_tran->ejecutatran($txtconsulta);
	
	return $mensaje;

}


sub updateVisa {
	my $object			= shift;
	my $id				= shift;
	my $nombre_tabla	= shift;
	my $query_tran		= shift;

	my $mensaje 	= "";
	my $monto 		= 0;
	my $monto_usd 	= 0;
	
	$monto_usd = $object->getProperty('item_visa');

	my $txtconsulta  = "UPDATE ".$nombre_tabla." ";
	$txtconsulta .= " SET monto	= '" . $monto . "', monto_usd = '" . $monto_usd . "'  ";
	$txtconsulta .= " WHERE id 	= " . $id;
 
	$Std::Config::debugging_digikol->ShowOnDebug('update monto valor : ' . $txtconsulta . '  <br>'); 
	
	my $mensaje = $query_tran->ejecutatran($txtconsulta);
	
	return $mensaje;

}

sub updateCrwRate {
	my $object			= shift;
	my $id				= shift;
	my $nombre_tabla	= shift;
	my $query_tran		= shift;

	my $mensaje 	= "";
	my $monto 		= 0;
	my $monto_usd 	= 0;
	
	$monto_usd = $object->getProperty('crw_rate');

	my $txtconsulta  = "UPDATE ".$nombre_tabla." ";
	$txtconsulta .= " SET monto_crw_rate	= '" . $monto_usd . "'   ";
	$txtconsulta .= " WHERE id 	= " . $id;
 
	$Std::Config::debugging_digikol->ShowOnDebug('update monto valor : ' . $txtconsulta . '  <br>'); 
	
	my $mensaje = $query_tran->ejecutatran($txtconsulta);
	
	return $mensaje;

}

sub updateTrf {
	my $object			= shift;
	my $id				= shift;
	my $nombre_tabla	= shift;
	my $query_tran		= shift;

	my $mensaje 	= "";
	my $monto 		= 0;
	my $monto_usd 	= 0;
	
	$monto_usd = $object->getProperty('item_trf');
	my $monto_route = $object->getProperty('item_route');
	my $monto_delay = $object->getProperty('item_delay');

	my $txtconsulta  = "UPDATE ".$nombre_tabla." ";
	$txtconsulta .= " SET monto	= '" . $monto . "' , monto_usd = '" . $monto_usd . "' , monto_route = '" . $monto_route . "' , monto_delay = '" . $monto_delay . "'  ";
	$txtconsulta .= " WHERE id 	= " . $id;
 
	$Std::Config::debugging_digikol->ShowOnDebug('update monto valor : ' . $txtconsulta . '  <br>'); 
	
	my $mensaje = $query_tran->ejecutatran($txtconsulta);
	
	return $mensaje;

}

sub updateHotel {
	my $object			= shift;
	my $id				= shift;
	my $nombre_tabla	= shift;
	my $query_tran		= shift;

	my $mensaje 	= "";
	my $monto 		= 0;
	my $monto_usd 	= 0;
	
	my $hotel = $object->getProperty('hotel');
	my $meal = $object->getProperty('meal');
	$monto_usd = $hotel + $meal;

	my $txtconsulta  = "UPDATE ".$nombre_tabla." ";
	$txtconsulta .= " SET monto	= '" . $monto . "' , monto_usd = '" . $monto_usd . "'  , monto_room = '" . $hotel . "'  , monto_meal = '" . $meal . "'  ";
	$txtconsulta .= " WHERE id 	= " . $id;
 
	$Std::Config::debugging_digikol->ShowOnDebug('update monto valor : ' . $txtconsulta . '  <br>'); 
	
	my $mensaje = $query_tran->ejecutatran($txtconsulta);
	
	return $mensaje;

}

sub updateValorisation {
	my $object			= shift;
	my $id				= shift;
	my $nombre_tabla	= shift;
	my $query_tran		= shift;
	my $id_categoria	= shift;

	my $mensaje 	= "";
	my $monto 		= $object->getProperty('monto');
	my $monto_usd 	= $object->getProperty('monto_usd');
	my $monto_errand_upon 	= $object->getProperty('monto_errand_upon');

	if (!$monto){
		$monto = 0;
	}
	if (!$monto_usd){
		$monto_usd = 0;
	}	
	if (!$monto_errand_upon){
		$monto_errand_upon = 0;
	}	
	
	my $update_txt = "monto	= '" . $monto . "' , monto_usd = '" . $monto_usd . "' ";
	if ($id_categoria eq "crew_rates"){
		$update_txt = " monto_crw_rate = '" . $monto_usd . "' ";
	}
	if ($id_categoria eq $Crw::Config::cat_imm_off){
		$update_txt .= ", monto_errand_upon = '" .$monto_errand_upon. "' ";
	}
	
	my $txtconsulta  = "UPDATE ".$nombre_tabla." ";
	$txtconsulta .= " SET ".$update_txt."  ";
	$txtconsulta .= " WHERE id 	= " . $id;
 
	$Std::Config::debugging_digikol->ShowOnDebug('update monto valor : ' . $txtconsulta . '  <br>'); 
	
	my $mensaje = $query_tran->ejecutatran($txtconsulta);
	
	return $mensaje;

}

##Para buscar los items que aplican
sub getMontoItem{

	my $object			= shift;
	my $id_item			= shift;
	my $id_cliente		= shift;
	my $id_categoria	= shift;
	my $id_operacion	= shift;
	my $id_route		= shift;
	my $rango			= shift;
	my $room_size		= shift;
	my $port			= shift;
	my $voucher			= shift;
	
	my $query 			= Std::Query->new($object->{'CONEXION'});
	my $importe 		= 0;
	
	my $ft_count = length($port);
	
	if ($ft_count < 4){
		$port = "AR".$port;
	}
	
	my $where_adicional = "";
	
	my $id_metric = '';

	
	##transportation
	if ($id_categoria eq '4' or  $id_categoria eq '5'){
		
		$id_metric = 'CAR';
		
		##si el puerto es ushuaia, siempre va por CAR, sino aplica el if de 3 pasajeros
		if ($port ne 'ARUSH'){
			if ($rango > 2){
				$id_metric = 'PAX';
			}
		}
		if ($id_item eq $Crw::Config::transportation){
			$where_adicional .= " AND d.id_route = '".$id_route."' AND d.id_metric = '".$id_metric."' and d.id_puerto = '".$port."' and '".$rango."' BETWEEN val_desde AND val_hasta  
			";
		}elsif ($id_item eq $Crw::Config::trf_delay){
			$where_adicional .= " AND d.id_puerto = '".$port."' AND d.id_metric = '".$id_metric."' and '".$rango."' BETWEEN val_desde AND val_hasta  ";
		}
	}
	
	##hotel
	if ($id_categoria eq '6' or  $id_categoria eq '7'){
		
		if ($id_item eq $Crw::Config::room){
			$id_metric = 'SINGLE';
			
			if ($room_size eq 'DOUBLE MALE' or $room_size eq 'DOUBLE FEMALE'  or $room_size eq 'DOUBLE COUPLE'){
				$id_metric = 'DOUBLE';
			}
		}
		
		if ($id_item eq $Crw::Config::meal){
			
			$id_metric = 'STD';
			
			if ($voucher eq '50'){
				
				$id_metric = 'INCR';
			}
		}
		
		
		$where_adicional .= " AND d.id_metric = '".$id_metric."' and id_puerto = '".$port."'   ";
	}
	
	##crw_rate
	if ($id_categoria eq 'crw_rate'){
		$id_categoria = "1,2";
		$where_adicional .= " and ( '".$rango."' BETWEEN val_desde and val_hasta or (val_hasta = 0 or val_hasta is NULL))";
	} 
	

	#### query categoria 
	my $q = "";
	$q .="SELECT importe
	FROM nav_tarifaVenta_det d
	JOIN nav_tarifaVenta_cab c on d.id_tarifario = c.id_tarifario
	LEFT JOIN nav_crw_mov_cab mc on mc.id_cliente = c.cod_client
	JOIN nav_seasons s on s.id_season = c.id_temporada
	where c.cod_client = '".$id_cliente."' and s.id_season = '".$object->getProperty('id_season')."' and d.id_item = '".$id_item."' 
	and mc.id_operacion = '".$id_operacion."' and mc.id_categoria in (".$id_categoria.") ".$where_adicional."
	";
	
	$Std::Config::debugging_digikol->ShowOnDebug('query categoria  -> ' . $q . "<br> ");            

	my $q_rec 	= $query->queryrecord($q);
	
	my $importe	= $q_rec->{'importe'};
	
	if ($importe eq ""){
		$importe = 0;
	}
 
	return $importe;
}  


 
sub updateCrwCabecera{
	
	my $object			= shift;
	my $id_crw_mov		= shift;
	my $query_tran		= shift;
	
	my $txtconsulta  = "UPDATE nav_crw_mov_cab ";
	$txtconsulta .= " SET valorizado = 1 ";
	$txtconsulta .= " WHERE id_crw_mov 	= " . $id_crw_mov;
 
	$Std::Config::debugging_digikol->ShowOnDebug('update mov_crw_cab: ' . $txtconsulta . '  <br>'); 
	
	my $mensaje = $query_tran->ejecutatran($txtconsulta);
	
	return $mensaje;

}

sub updateCotizacion{
	
	my $object			= shift;
	my $id_operacion	= shift;
	my $query_tran		= shift;
	my $cotizacion		= shift;
	
	my $txtconsulta  = "UPDATE isa_operaciones_cab ";
	$txtconsulta .= " SET cotizacion = '".$cotizacion."' ";
	$txtconsulta .= " WHERE id_operacion 	= " . $id_operacion;
 
	$Std::Config::debugging_digikol->ShowOnDebug('update cotizacion: ' . $txtconsulta . '  <br>'); 
	
	my $mensaje = $query_tran->ejecutatran($txtconsulta);
	
	return $mensaje;

}

sub cierreMov{
	
	my $object			= shift;

	my $query       = Std::Query->new( $object->{'CONEXION'} );
	
	my $txtconsulta  = "UPDATE nav_crw_mov_cab ";
	$txtconsulta .= " SET cerrado = ".$object->getProperty('upd_value').", fecha_cierre = GETDATE() ";
	if ($object->getProperty('upd_value') eq '0'){
		$txtconsulta .= ", valorizado = ".$object->getProperty('upd_value')." ";
	}
	$txtconsulta .= " WHERE id_operacion 	= " . $object->getProperty('id_operacion');
 
	$Std::Config::debugging_digikol->ShowOnDebug('update mov_crw_cab_cierre: ' . $txtconsulta . '  <br>'); 
	
	my $txt_errores = $query->ejecuta($txtconsulta);

	return $txt_errores;

}

sub categoriesTables () {
	my $object	 	 = shift;
	my $id_operacion = shift;
	my $id_cliente 	 = shift;
	my $id_categoria = shift;

	my $fechaaux	= Std::Fecha->new();


	my $query= Std::Query->new($object->{'CONEXION'});
	my $queryst="";
	$queryst.=" SELECT c.id_crw_mov, c.id_modelo, m.estructura_sql, m.nombre_tabla, ioc.cotizacion
				FROM nav_crw_mov_cab c
				join isa_operaciones_cab ioc on c.id_operacion = ioc.id_operacion
				join nav_crw_modelos m on c.id_modelo = m.id_modelo
				where c.id_categoria = '".$id_categoria."' and c.id_operacion = '".$id_operacion."' ";
	
	my $q_rec = $query->queryrecord($queryst);
	my $id_crw_mov 		= $q_rec->{'id_crw_mov'};
	my $id_modelo 		= $q_rec->{'id_modelo'};
	my $estructura_sql	= $q_rec->{'estructura_sql'};
	my $nombre_tabla	= $q_rec->{'nombre_tabla'};
	my $cotizacion		= $q_rec->{'cotizacion'};

	$Std::Config::debugging_digikol->ShowOnDebug('query mov cab  -> ' . $queryst . "<br> ");            
	
	if (!$id_crw_mov){
		my $listado_html .= "<b>There is no data uploaded for this category.<b>";
		return $listado_html;
	}

	my $query= Std::Query->new($object->{'CONEXION'});
	my $queryst="";
	$queryst.=" SELECT campo_xls, campo_sql, tipo_dato
				FROM nav_crw_campos
				where id_modelo = '".$id_modelo."' order by orden ";
	
	$query->querymultiple($queryst);
	
	my $arreglo_estructura = $query->getfilas();
	my $cant_estructura	   = $query->getcantfilas();
	
	
	
	my $listado_html	="";
	
	$listado_html .= "<table border=\"1\" width='100%' cellpadding=\"2\" cellspacing=\"0\">\n";
	
    for (my $x=0; $x<$cant_estructura; $x++){

		#==== Header de la Columna
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty("name","tit_".$arreglo_estructura->[$x]{'campo_xls'}."" );
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTextoChico);
		$tag->setproperty('content',"".$arreglo_estructura->[$x]{'campo_xls'}."");
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	
	}
	
	#==== Header de la Columna
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty("name","tit_amount" );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTextoChico);
	$tag->setproperty('content',"Amount in Pesos");
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();		
	
	#==== Header de la Columna
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty("name","tit_amount" );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTextoChico);
	$tag->setproperty('content',"Pesos restated to USD");
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();	
	
	if ($id_categoria eq $Crw::Config::cat_imm_off){
		#==== Header de la Columna
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty("name","tit_errand" );
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTextoChico);
		$tag->setproperty('content',"Errand upon USD");
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();	
		
	}

	#==== Header de la Columna
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty("name","tit_Amount_usd" );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTextoChico);
	$tag->setproperty('content',"Amount USD");
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty("name","tit_Amount_usd" );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTextoChico);
	$tag->setproperty('content',"Summarized Amount");
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	my $query= Std::Query->new($object->{'CONEXION'});
	my $queryst="";
	$queryst.=" SELECT *
				from ".$nombre_tabla."
				where id_crw_mov = '".$id_crw_mov."' ";
	
	$query->querymultiple($queryst);
	
	my $arreglo_datos = $query->getfilas();
	my $cant_datos    = $query->getcantfilas();

	#==== Campo TABLA
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','nombre_tabla');
	$tag->setproperty('value',$nombre_tabla);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Campo tipo_cantidad de registros
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_cant_rec');
	$tag->setproperty('value',$cant_datos);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
    for (my $x_d=0; $x_d<$cant_datos; $x_d++)
	{
		
        $listado_html .= "<tr>\n";
					
		for (my $x=0; $x<$cant_estructura; $x++){	
			
			my $campo_sql = $arreglo_estructura->[$x]{'campo_sql'};
			
			my $value = uc $arreglo_datos->[$x_d]{$campo_sql};
			
			if ($campo_sql eq 'country'){
				$value = $object->getCountryEn($value);
			}
			
			if ($arreglo_estructura->[$x]{'tipo_dato'} eq "date"){
				if ($arreglo_datos->[$x_d]{$campo_sql} eq '1900-01-01'){
					$campo_sql = "";
				}
			}elsif ($arreglo_estructura->[$x]{'tipo_dato'} eq "decimal"){
				my $numero = Std::Numero->new($arreglo_datos->[$x_d]{$campo_sql});
				$value=$numero->FormatoNumero('DECIMAL',5);
			}
	
			
			#==== Campo  
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','campo' . $x_d);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChico);
			$tag->setproperty('content', $value);
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
		}

		#==== Campo id
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','id_' . $x_d);
		$tag->setproperty('value',$arreglo_datos->[$x_d]{'id'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		my $content = '';
		
		if ($arreglo_datos->[$x_d]{'monto'}){
			my $numero = Std::Numero->new($arreglo_datos->[$x_d]{'monto'});
			$content=$numero->FormatoNumero('decimal','5');
		}
	
	
		my $campoaux = Std::HTMLObject->new();	
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name','monto_' . $x_d);
		##$campoaux->setproperty('value',$precio_unitario);
		$campoaux->setproperty('value',$content);
		my $atributos=undef;
		$atributos->{'size'}='8';
		$atributos->{'maxlength'}='7';
		$campoaux->setproperty('atributos',$atributos);
		###$campoaux->setproperty('nulos','Y');
		
		#==== Campo monto
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','monto_' . $x_d);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content', $campoaux->gethtml());
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		my $content = '';
		
		if ($arreglo_datos->[$x_d]{'monto'}){
			$content = $arreglo_datos->[$x_d]{'monto'} / $cotizacion;
			my $numero = Std::Numero->new($content);
			$content=$numero->FormatoNumero('MONEDA');
		}
	
		#==== Campo monto
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','monto_pes' . $x_d);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content', $content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		if ($id_categoria eq $Crw::Config::cat_imm_off){
			
			my $content = '';
		
			if ($arreglo_datos->[$x_d]{'monto_errand_upon'}){
				my $numero = Std::Numero->new($arreglo_datos->[$x_d]{'monto_errand_upon'});
				$content=$numero->FormatoNumero('DECIMAL','5');
			}
			
			#==== Campo monto_errand_upon
			my $campoaux = Std::HTMLObject->new();	
			$campoaux->setproperty('tipo','text');
			$campoaux->setproperty('name','monto_errand_upon_' . $x_d);
			##$campoaux->setproperty('value',$precio_unitario);
			$campoaux->setproperty('value',$content);
			my $atributos=undef;
			$atributos->{'size'}='8';
			$atributos->{'maxlength'}='7';
			$campoaux->setproperty('atributos',$atributos);
			###$campoaux->setproperty('nulos','Y');
			
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','monto_errand_upon_' . $x_d);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
			$tag->setproperty('content', $campoaux->gethtml());
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
			
		}
		
		my $content = '';
		
		if ($arreglo_datos->[$x_d]{'monto_usd'}){
			my $numero = Std::Numero->new($arreglo_datos->[$x_d]{'monto_usd'});
			$content=$numero->FormatoNumero('DECIMAL','5');
		}
		
		#==== Campo monto_usd
		my $campoaux = Std::HTMLObject->new();	
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name','monto_usd_' . $x_d);
		##$campoaux->setproperty('value',$precio_unitario);
		$campoaux->setproperty('value',$content);
		my $atributos=undef;
		$atributos->{'size'}='8';
		$atributos->{'maxlength'}='7';
		$campoaux->setproperty('atributos',$atributos);
		###$campoaux->setproperty('nulos','Y');
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','monto_usd_' . $x_d);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content', $campoaux->gethtml());
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();

		my $content = '';
		
		if ($arreglo_datos->[$x_d]{'monto'}){
			$content = $arreglo_datos->[$x_d]{'monto'} / $cotizacion;
			$content = $content + $arreglo_datos->[$x_d]{'monto_usd'};
			if ($id_categoria eq $Crw::Config::cat_imm_off){
				$content = $content + $arreglo_datos->[$x_d]{'monto_errand_upon'};
			}
			my $numero = Std::Numero->new($content);
			$content=$numero->FormatoNumero('MONEDA');
		}
	
		#==== Campo monto
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','monto_total' . $x_d);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content', $content);
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();		
			
		$listado_html .= "</tr>\n"; 

	}
	 
	
    if ( $cant_datos == 0 )
    {
        $listado_html .= "<tr>\n";
		$listado_html .= "<td colspan = '5'>There is no data uploaded for this categorie</td>";
		$listado_html .= "</tr>\n";   
		$listado_html .= "<tr>\n";
		$listado_html .= "</table>\n";
	} else {

		$listado_html .= "</table>\n";
		##<input name='boton' id='boton'  type='button' value='Download Excel' onclick=\"window.open(\'".$Crw::Config::crw_valorisation."?action=xls&id_operacion=".$id_operacion."&id_categoria=".$id_categoria."&id_cliente=".$id_cliente."', '_blank');\" class='botonform'>
		$listado_html .="<br><div align='right'><input name='boton'  id='boton' type='submit' value='Save changes' class='botonform' >
		<input name='boton' id='boton'  type='button' value='Download Excel' onclick=\"window.open(\'".$Crw::Config::crw_valorisation."?action=xls_cliente&id_operacion=".$id_operacion."&id_categoria=".$id_categoria."&id_cliente=".$id_cliente."', '_blank');\" class='botonform'></div>		
		";
		
		

	}	
	
	return $listado_html;
   
}

sub crewRatesTable () {
	my $object	 	 = shift;
	my $id_operacion = shift;
	my $id_cliente 	 = shift;

	my $fechaaux	= Std::Fecha->new();

	##las categorias de immigration
	my $id_categoria = $Crw::Config::cat_imm_on;


	my $query= Std::Query->new($object->{'CONEXION'});
	my $queryst="";
	$queryst.=" SELECT c.id_modelo, m.estructura_sql, m.nombre_tabla
				FROM nav_crw_mov_cab c
				join nav_crw_modelos m on c.id_modelo = m.id_modelo
				where c.id_categoria in ('".$id_categoria."','".$Crw::Config::cat_imm_off."') and c.id_operacion = '".$id_operacion."' ";
	
	my $q_rec = $query->queryrecord($queryst);
	my $id_modelo 		= $q_rec->{'id_modelo'};
	my $estructura_sql	= $q_rec->{'estructura_sql'};
	my $nombre_tabla	= $q_rec->{'nombre_tabla'};
	
	(my $arreglo_id_crew_mov, my $cant_id_crw_mov) = $object->getIdCrwMovsImm($id_operacion);

	my $id_crw_movs = '';
	
	for (my $x=0; $x<$cant_id_crw_mov; $x++){
		if ($x >0){
			$id_crw_movs .= ','
		}
		$id_crw_movs .= $arreglo_id_crew_mov->[$x]{'id_crw_mov'};
	}
	my $id_crw_mov_off = $arreglo_id_crew_mov->[0]{'id_crw_mov'};
	
	$Std::Config::debugging_digikol->ShowOnDebug('query mov cab  -> ' . $queryst . "<br> ");            
	
	if (!$id_crw_movs){
		my $listado_html .= "<b>There is no data uploaded for this category.<b>";
		return $listado_html;
	}

	my $query= Std::Query->new($object->{'CONEXION'});
	my $queryst="";
	$queryst.=" SELECT campo_xls, campo_sql, tipo_dato
				FROM nav_crw_campos
				where id_modelo = '".$id_modelo."' ";
	
	$query->querymultiple($queryst);
	
	my $arreglo_estructura = $query->getfilas();
	my $cant_estructura	   = $query->getcantfilas();
	
	
	
	my $listado_html	="";
	
	$listado_html .= "<table border=\"1\" width='100%' cellpadding=\"2\" cellspacing=\"0\">\n";
	
	#==== Header de la Columna
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty("name","tit_row" );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTextoChico);
	$tag->setproperty('content',"ROW");
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Header de la Columna
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty("name","tit_type" );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTextoChico);
	$tag->setproperty('content',"Type");
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
    for (my $x=0; $x<$cant_estructura; $x++){

		#==== Header de la Columna
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty("name","tit_".$arreglo_estructura->[$x]{'campo_xls'}."" );
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTextoChico);
		$tag->setproperty('content',"".$arreglo_estructura->[$x]{'campo_xls'}."");
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
	
	}
	
	#==== Header de la Columna
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','celda');
	$tag->setproperty("name","tit_Amount_usd" );
	$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTituloTextoChico);
	$tag->setproperty('content',"Amount USD");
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	my $query= Std::Query->new($object->{'CONEXION'});
	my $queryst="";
	$queryst.=" SELECT id, ".$estructura_sql.", case when id_crw_mov = '".$id_crw_mov_off."' then 'OFF' else 'ON' end as type, row_number() OVER(order by case when status = 'CREW' then '1' ELSE status end , id) as row, monto_crw_rate
				from ".$nombre_tabla."
				where id_crw_mov in (".$id_crw_movs.")
				order by case when status = 'CREW' then '1'
				ELSE status end
				, id
				";
	
	$query->querymultiple($queryst);
	
	$Std::Config::debugging_digikol->ShowOnDebug('  query_datos ' . $queryst.'<br>');
	
	my $arreglo_datos = $query->getfilas();
	my $cant_datos    = $query->getcantfilas();

	#==== Campo tarifa
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','nombre_tabla');
	$tag->setproperty('value',$nombre_tabla);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
	#==== Campo tipo_cantidad de registros
	my $tag = Std::HTMLObject->new();	
	$tag->setproperty('tipo','hidden');
	$tag->setproperty('name','h_cant_rec');
	$tag->setproperty('value',$cant_datos);
	my $atributos=undef;
	$tag->setproperty('atributos',$atributos);
	$listado_html.=$tag->gethtml();
	
    for (my $x_d=0; $x_d<$cant_datos; $x_d++)
	{
		
        $listado_html .= "<tr>\n";
		
		#==== Campo ROW
		  
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','row_' . $x_d);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChico);
		$tag->setproperty('content', $arreglo_datos->[$x_d]{'row'}); 
		my $atributos=undef;  
		$tag->setproperty('atributos',$atributos); 
		$listado_html.=$tag->gethtml();
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','row_' . $x_d);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChico);
		$tag->setproperty('content', $arreglo_datos->[$x_d]{'type'}); 
		my $atributos=undef;  
		$tag->setproperty('atributos',$atributos); 
		$listado_html.=$tag->gethtml();
		
		for (my $x=0; $x<$cant_estructura; $x++){	
		
		
			
			my $campo_sql = $arreglo_estructura->[$x]{'campo_sql'};
			
			if ($arreglo_estructura->[$x]{'tipo_dato'} eq "date"){
				if ($arreglo_datos->[$x_d]{$campo_sql} eq '1900-01-01'){
					$campo_sql = "";
				}
			}
			
			#==== Campo  
			my $tag = Std::HTMLObject->new();	
			$tag->setproperty('tipo','celda');
			$tag->setproperty('name','campo' . $x_d);
			$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaTextoChico);
			$tag->setproperty('content', $arreglo_datos->[$x_d]{$campo_sql});
			my $atributos=undef;
			$tag->setproperty('atributos',$atributos);
			$listado_html.=$tag->gethtml();
		}

		#==== Campo id
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','hidden');
		$tag->setproperty('name','id_' . $x_d);
		$tag->setproperty('value',$arreglo_datos->[$x_d]{'id'});
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
		my $content = '';
		
		if ($arreglo_datos->[$x_d]{'monto_crw_rate'}){
			my $numero = Std::Numero->new($arreglo_datos->[$x_d]{'monto_crw_rate'});
			$content=$numero->FormatoNumero('DECIMAL','5');
		}
		#==== Campo monto_usd
		my $campoaux = Std::HTMLObject->new();	
		$campoaux->setproperty('tipo','text');
		$campoaux->setproperty('name','monto_usd_' . $x_d);
		##$campoaux->setproperty('value',$precio_unitario);
		$campoaux->setproperty('value',$content);
		my $atributos=undef;
		$atributos->{'size'}='8';
		$atributos->{'maxlength'}='7';
		$campoaux->setproperty('atributos',$atributos);
		###$campoaux->setproperty('nulos','Y');
		
		my $tag = Std::HTMLObject->new();	
		$tag->setproperty('tipo','celda');
		$tag->setproperty('name','monto_usd_' . $x_d);
		$tag->setproperty('clasecss',$Std::Theme::EstiloCeldaNumero);
		$tag->setproperty('content', $campoaux->gethtml());
		my $atributos=undef;
		$tag->setproperty('atributos',$atributos);
		$listado_html.=$tag->gethtml();
		
			
		$listado_html .= "</tr>\n"; 

	 }

    if ( $cant_datos == 0 )
    {
        $listado_html .= "<tr>\n";
		$listado_html .= "<td colspan = '5'>There is no data uploaded for this categorie</td>";
		$listado_html .= "</tr>\n";   
		$listado_html .= "<tr>\n";
		$listado_html .= "</table>\n";
	} else {	
		$listado_html .= "</table>\n";
		
		$listado_html .="<br><div align='right'><input name='boton'  id='boton' type='submit' value='Save changes' class='botonform' ><input name='boton' id='boton'  type='button' value='Download Excel' onclick=\"window.open(\'".$Crw::Config::crw_valorisation."?action=xls_cliente&id_operacion=".$id_operacion."&id_categoria=crew_rates&id_cliente=".$id_cliente."', '_blank');\" class='botonform'></div>";
		

		$listado_html .= "</table>\n";
	}	
	
	return $listado_html;
   
}

sub getSolapasCategories () {
	my $object					= shift;
	my $categoria_selected		= shift;

    my $listado_html	="";
    my $validaciones	="";

	my $solapas = Std::Solapas->new();
	
	
	(my $arreglo_cat, my $cant_cat) = $object->getCategories();
	
	
	for (my $x=0; $x<$cant_cat; $x++){	

		#=== Cargo Solapa de Resumen
		my $link	= $Crw::Config::crw_valorisation . "?action=view&id_operacion=" . $object->getProperty('id_operacion') . "&id_cliente=".$object->getProperty('id_cliente')."&id_categoria=".$arreglo_cat->[$x]{'id_categoria'}."";
		
		if ($categoria_selected eq $arreglo_cat->[$x]{'id_categoria'})
			{$solapas->agregosolapa($arreglo_cat->[$x]{'nombre_corto'},$link,'SELECTED');}
		else
			{$solapas->agregosolapa($arreglo_cat->[$x]{'nombre_corto'},$link);}

	}
	
	#=== Cargo Solapa de Resumen
	my $link	= $Crw::Config::crw_valorisation . "?action=view&id_operacion=" . $object->getProperty('id_operacion') . "&id_cliente=".$object->getProperty('id_cliente')."&id_categoria=crew_rates";
		
	if ($categoria_selected eq 'crew_rates')
		{$solapas->agregosolapa('Crew Fee',$link,'SELECTED');}
	else
		{$solapas->agregosolapa('Crew Fee',$link);}
	
	return $solapas->gethtml();
}

sub getCategories () {
	my $object	= shift;
	
	my $query= Std::Query->new($object->{'CONEXION'});
	my $queryst="";
	$queryst.=" SELECT id_categoria, nombre_corto
				FROM nav_crw_categories
				where on_off is not null order by nombre_corto ";
	
	$query->querymultiple($queryst);
	
	my $arreglo	= $query->getfilas();
	my $cant  	= $query->getcantfilas();	
	
	return $arreglo, $cant;
	
}

sub getIdCrwMovsImm () {
	my $object		 = shift;
	my $id_operacion = shift;

	my $id_categoria = $Crw::Config::cat_imm_on.','.$Crw::Config::cat_imm_off;
	
	my $query = Std::Query->new($object->{'CONEXION'});
	my $queryst="";
	$queryst.=" SELECT c.id_crw_mov
				FROM nav_crw_mov_cab c
				join nav_crw_modelos m on c.id_modelo = m.id_modelo
				where c.id_categoria in (".$id_categoria.") and c.id_operacion = '".$id_operacion."' 
				order by c.id_categoria
				";
	
	$query->querymultiple($queryst);
	
	my $arreglo	= $query->getfilas();
	my $cant  	= $query->getcantfilas();	
	
	return $arreglo, $cant;
	
}

sub generateXls () {
	my $object			= shift;
	my $id_categoria	= shift;
	my $id_operacion	= shift;
	my $id_cliente		= shift;
	
	my $sep_campo		    = ";";
	my $sep_registro	    = "\n";
	
    
    my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "";
	
	my $query= Std::Query->new($object->{'CONEXION'});
	
	my $crw_rate = '';
	
	if ($id_categoria eq 'crew_rates'){
		$crw_rate = 1;
		$id_categoria = $Crw::Config::cat_imm_on;
	}

	my $queryst="";
	$queryst.=" SELECT c.id_crw_mov, c.id_modelo, m.estructura_sql, m.nombre_tabla
				FROM nav_crw_mov_cab c
				join nav_crw_modelos m on c.id_modelo = m.id_modelo
				where c.id_categoria = '".$id_categoria."' and c.id_operacion = '".$id_operacion."' ";
	
	my $q_rec 			= $query->queryrecord($queryst);
	my $id_crw_mov 		= $q_rec->{'id_crw_mov'};
	my $id_modelo 		= $q_rec->{'id_modelo'};
	my $estructura_sql	= $q_rec->{'estructura_sql'};
	my $nombre_tabla	= $q_rec->{'nombre_tabla'};
	
	if ($crw_rate){ 
		
		$file_name = "crw_rate_". $$ . ".xls";

	}else{
	
		$file_name = $nombre_tabla . "_". $$ . ".xls";
	}
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	open F_LOG, "> ../../log/valorisation.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
	# Create a new workbook and add a worksheet
	my $archivo   = $Crw::Config::dirarchivosexcel  .  $file_name;

	my $workbook  = Spreadsheet::WriteExcel->new($archivo);
	my $worksheet = $workbook->add_worksheet();

	# Agrego el Encabezado
	# Create a format
	my $header = $workbook->add_format();
	$header->set_bold();
	$header->set_size(12);
	$header->set_border(2);
	$header->set_border_color('black');
	$header->set_bg_color('silver');
	
	
	# Create a format
	my $f_price_head = $workbook->add_format();
	$f_price_head->set_bold();
	$f_price_head->set_size(12);
	$f_price_head->set_align('right');
	$f_price_head->set_num_format('0.00');
	$f_price_head->set_border(2);
	$f_price_head->set_border_color('black');
	$f_price_head->set_bg_color('silver');
	
	# Create a format
	my $f_text = $workbook->add_format();
	$f_text->set_size(12);
	$f_text->set_align('left');
	$f_text->set_border(1);
	$f_text->set_border_color('black');
	
	# Create a format
	my $f_price = $workbook->add_format();
	$f_price->set_size(12);
	$f_price->set_align('right');
	$f_price->set_num_format('0.00');
	$f_price->set_border(1);
	$f_price->set_border_color('black');
	
			
	# Create a format
	my $f_date = $workbook->add_format();
	$f_date->set_size(12);
	$f_date->set_align('left');
	$f_date->set_num_format('dd.mm.yyyy');
	$f_date->set_border(1);
	$f_date->set_border_color('black');
		
	my $listado_html	="";
	
	$listado_html .= "<table border=\"1\" width='100%' cellpadding=\"2\" cellspacing=\"0\">\n";
	
	my $queryst="";
	$queryst.=" SELECT campo_xls, campo_sql, tipo_dato
				FROM nav_crw_campos
				where id_modelo = '".$id_modelo."' ";
	
	$query->querymultiple($queryst);
	
	my $arreglo_estructura = $query->getfilas();
	my $cant_estructura	   = $query->getcantfilas();
	
	my $head_line = 0;
	
	my $cant_columns = 0;
    for (my $x=0; $x<$cant_estructura; $x++){

		$worksheet->set_column($x, $x, 20);

		$worksheet->write($head_line, $x, $arreglo_estructura->[$x]{'campo_xls'}, $header);
		$cant_columns++;
	
	}

	$worksheet->set_column(($cant_columns), ($cant_columns), 20);
	$worksheet->set_column(($cant_columns+1), ($cant_columns+1), 20);

	if ($crw_rate){
		$worksheet->write($head_line, ($cant_columns), "Type", 	$header);
		$worksheet->write($head_line, ($cant_columns+1), "Amount USD", 	$header);
	}else{
		$worksheet->write($head_line, ($cant_columns), "Amount", 	$header);
		$worksheet->write($head_line, ($cant_columns+1), "Amount USD", $header);
	}
	
	my $cant_columns = $cant_columns +1;
	
	my $rec_line = $head_line + 1;	
	
	my $queryst="";
	
	if ($crw_rate){
		
		(my $arreglo_id_crew_mov, my $cant_id_crw_mov) = $object->getIdCrwMovsImm($id_operacion);


		my $id_crw_movs = '';
	
		for (my $x=0; $x<$cant_id_crw_mov; $x++){
			if ($x >0){
				$id_crw_movs .= ','
			}
			$id_crw_movs .= $arreglo_id_crew_mov->[$x]{'id_crw_mov'};
		}
		
		my $id_crw_mov_off = $arreglo_id_crew_mov->[0]{'id_crw_mov'};

		$queryst.=" SELECT ".$estructura_sql.", monto_crw_rate, case when id_crw_mov = '".$id_crw_mov_off."' then 'OFF' else 'ON' end as type
				from ".$nombre_tabla."
				where id_crw_mov in (".$id_crw_movs.") 
				order by case when status = 'CREW' then '1'
				ELSE status end
				, id
				";
	}else{
		$queryst.=" SELECT ".$estructura_sql.", monto, monto_usd
				from ".$nombre_tabla."
				where id_crw_mov = '".$id_crw_mov."' ";
	}
	
	$query->querymultiple($queryst);
	  
	my $arreglo_datos = $query->getfilas();
	my $cant_datos    = $query->getcantfilas();

    for (my $x_d=0; $x_d<$cant_datos; $x_d++){
		# Armo Linea
		my $cant_columns_data = 0;
		
		for (my $x=0; $x<$cant_estructura; $x++){

			my $campo_sql = $arreglo_estructura->[$x]{'campo_sql'};

			$worksheet->write($rec_line, $x, $arreglo_datos->[$x_d]{$campo_sql} ,	'');
			$cant_columns_data++;
		}
		
		if ($crw_rate){
			
			$worksheet->write($rec_line, ($cant_columns_data), $arreglo_datos->[$x_d]{'type'},$f_price);
			$worksheet->write($rec_line, ($cant_columns_data+1), $arreglo_datos->[$x_d]{'monto_crw_rate'},$f_price);

			
		}else{
		
			$worksheet->write($rec_line, ($cant_columns_data), $arreglo_datos->[$x_d]{'monto'},	$f_price);
			$worksheet->write($rec_line, ($cant_columns_data+1), $arreglo_datos->[$x_d]{'monto_usd'}, $f_price);
		}
		
		$rec_line += 1;

	} 
	    
	# Cierro el Archivo Excel 
	$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución excel crw \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;


}

sub generateXlsImm() {
	my $object			= shift;
	my $id_categoria	= shift;
	my $id_operacion	= shift;
	my $id_cliente		= shift;
	
	my $sep_campo		    = ";";
	my $sep_registro	    = "\n";
	
    
    my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "";
	
	my $query= Std::Query->new($object->{'CONEXION'});
	
	my $on_off = '';
	
	if ($id_categoria eq '1'){
		$on_off = 'OFF';
	} elsif ($id_categoria eq '2'){
		$on_off = 'ON';
	}
	
	my $fechaaux	= Std::Fecha->new(); 

	my $queryst="";
	$queryst.=" SELECT c.id_crw_mov, o.cotizacion, p.descripcion as puerto, b.nombre as buque, ".$fechaaux->getSqlServerSelect('fecha_salida_real', 'fecha_salida_real') ."
				FROM nav_crw_mov_cab c
				JOIN isa_operaciones_cab o on c.id_operacion = o.id_operacion
				JOIN isa_operaciones_puertos op on o.id_operacion = op.id_operacion and op.parada = 1
				JOIN isa_puertos p on op.id_puerto = p.id_puerto
				JOIN isa_buques b on o.id_buque = b.id_buque
				
				where c.id_categoria = '".$id_categoria."' and c.id_operacion = '".$id_operacion."' ";
	
	my $q_rec 			= $query->queryrecord($queryst);
	my $id_crw_mov 		= $q_rec->{'id_crw_mov'};
	$Std::Config::debugging_digikol->ShowOnDebug('query cabecera:  ' . $queryst . '<br>'); 

	
	$file_name = "Imm".$on_off."_". $$ . ".xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>'); 
	
	open F_LOG, "> ../../log/valorisation.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	 
	# Creo el Archivo Excel  
    # Create a new workbook and add a worksheet
	my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

    my $workbook  = Spreadsheet::WriteExcel->new($archivo);
    my $worksheet = $workbook->add_worksheet();
	
	
	my $gris = $workbook->set_custom_color(40, 242, 242, 242);
	
	# Agrego el Encabezado
    # Create a format for the column headings
    my $header = $workbook->add_format();
    $header->set_bold();
    $header->set_size(12);
	$header->set_border(2);
	$header->set_border_color('black');
	$header->set_bg_color('silver');
	$header->set_align('center');
	$header->set_text_wrap();
	$header->set_align('vcenter');

    # Create a format vessel
    my $f_vessel = $workbook->add_format();
    $f_vessel->set_bold();
    $f_vessel->set_size(22);
	$f_vessel->set_top(1);


    # Create a format titulo
    my $titulo = $workbook->add_format();
    $titulo->set_bold();
    $titulo->set_size(10);

   # Create a format titulo
    my $titulo_gris = $workbook->add_format();
    $titulo_gris->set_bold();
    $titulo_gris->set_size(10);
	$titulo_gris->set_bg_color($gris);

    # Create a format titulo_borde
    my $titulo_borde_gris = $workbook->add_format();
    $titulo_borde_gris->set_bold();
    $titulo_borde_gris->set_size(10);
	$titulo_borde_gris->set_bottom(1);
	$titulo_borde_gris->set_bg_color($gris);

    # Create a format titulo_borde
    my $titulo_borde_gris_izq = $workbook->add_format();
    $titulo_borde_gris_izq->set_bold();
    $titulo_borde_gris_izq->set_size(10);
	$titulo_borde_gris_izq->set_bottom(1);
	$titulo_borde_gris_izq->set_bg_color($gris);
	$titulo_borde_gris_izq->set_align('left');
	
    # Create a format titulo_borde
    my $titulo_borde = $workbook->add_format();
    $titulo_borde->set_bold();
    $titulo_borde->set_size(10);
	$titulo_borde->set_bottom(1);

    # Create a format vessel_name
    my $f_vessel_name = $workbook->add_format();
    $f_vessel_name->set_bold();
    $f_vessel_name->set_size(22);
	$f_vessel_name->set_top(1);
	$f_vessel_name->set_bg_color($gris);

    # Create a format vessel_name
    my $f_vessel_next = $workbook->add_format();
    $f_vessel_next->set_bold();
    $f_vessel_next->set_size(22);
	$f_vessel_next->set_top(1);


	##$f_vessel_name->set_bg_color('silver');
	
    # Create a format for the stock price
    my $f_price_head = $workbook->add_format();
    $f_price_head->set_bold();
    $f_price_head->set_size(10);
    $f_price_head->set_align('right');
    $f_price_head->set_num_format('0.00');
	$f_price_head->set_border(2);
	$f_price_head->set_border_color('black');
	$f_price_head->set_bg_color('silver');
	
    # Create a format for the stock price
    my $f_text = $workbook->add_format();
    $f_text->set_size(10);
    $f_text->set_align('left');
	$f_text->set_border(1);
	$f_text->set_border_color('black');

    # Create a format for the f_text_center
    my $f_text_center = $workbook->add_format();
    $f_text_center->set_size(10);
    $f_text_center->set_align('center');
	$f_text_center->set_border(1);
	$f_text_center->set_border_color('black');

    # Create a format for the f_text_right
    my $f_text_right = $workbook->add_format();
    $f_text_right->set_size(10);
    $f_text_right->set_align('right');
	$f_text_right->set_border(1);
	$f_text_right->set_border_color('black');
	
    # Create a format for the stock price
    my $f_price = $workbook->add_format();
    $f_price->set_size(10);
    $f_price->set_align('right');
    $f_price->set_num_format('0.00');
	$f_price->set_border(1);
	$f_price->set_border_color('black');

    # Create a format for the stock f_price_total
    my $f_price_total = $workbook->add_format();
    $f_price_total->set_size(10);
    $f_price_total->set_align('right');
    $f_price_total->set_num_format('0.00');
    $f_price_total->set_bold();

 		
    # Create a format for the stock volume
    my $f_date = $workbook->add_format();
    $f_date->set_size(10);
    $f_date->set_align('left');
    $f_date->set_num_format('dd.mm.yyyy');
	$f_date->set_border(1);
	$f_date->set_border_color('black');
	
	my $f_department = $workbook->add_format();
	$f_department->set_size(10);
	$f_department->set_align('left');
	$f_department->set_border(1);
	$f_department->set_border_color('black');
	$f_department->set_bold();
	$f_department->set_color('white');
	$f_department->set_bg_color('black');
	
    # Create a format subtotal
    my $f_subtotal = $workbook->add_format();
    $f_subtotal->set_size(10);
	$f_subtotal->set_align('right');

    # Create a format total
    my $f_total = $workbook->add_format();
    $f_total->set_bold();
    $f_total->set_size(11);
	$f_total->set_align('right');
	
	my $n_column = 0;

	if ($on_off eq 'OFF'){
		$n_column = 1;
	}

	
	##$worksheet->insert_image('E1', $Std::Config::unidad_disco.'/Servidor/isa/public_html/share/grafs/logoNAV.jpg', 0, 0, 1.75, 1.5);
	$worksheet->insert_image('D1', $Std::Config::unidad_disco.'/Servidor/isa/public_html/share/grafs/logoNAVxls.png', 0, 0, 0.5, 0.5);
		
	$worksheet->write(10, 1, $q_rec->{'puerto'}.' PORT', 	$titulo);
	
	$worksheet->write(12, 1, 'VESSEL:', 	$f_vessel);
	$worksheet->write(12, 2, $q_rec->{'buque'}, 	$f_vessel_name);
	$worksheet->write(12, 3, '', 	$f_vessel_name);
	$worksheet->write(12, 4, '', 	$f_vessel_next);
	$worksheet->write(12, 5, '', 	$f_vessel_next);
	$worksheet->write(12, 6, '', 	$f_vessel_next);
	$worksheet->write(12, 7, '', 	$f_vessel_next);
	$worksheet->write(12, 8, '', 	$f_vessel_next);
	$worksheet->write(12, 9, '', 	$f_vessel_next);
	$worksheet->write(12, 10, '', 	$f_vessel_next);
	$worksheet->write(12, 10+$n_column, '', 	$f_vessel_next);
	$worksheet->write(13, 1, 'SAILED:', 	$titulo);
	$worksheet->write(13, 2, $q_rec->{'fecha_salida_real'}, 	$titulo_gris);
	$worksheet->write(13, 3, '', 	$titulo_gris);
	$worksheet->write(14, 1, 'RATE OF EXCHANGE:', 	$titulo_borde);
	$worksheet->write(14, 2, $q_rec->{'cotizacion'}, 	$titulo_borde_gris_izq);
	$worksheet->write(14, 3, '', 	$titulo_borde_gris);
	$worksheet->write(14, 4, '', 	$titulo_borde);
	$worksheet->write(14, 5, '', 	$titulo_borde);
	$worksheet->write(14, 6, '', 	$titulo_borde);
	$worksheet->write(14, 7, '', 	$titulo_borde);
	$worksheet->write(14, 8, '', 	$titulo_borde);
	$worksheet->write(14, 9, '', 	$titulo_borde);
	$worksheet->write(14, 10, '', 	$titulo_borde);
	$worksheet->write(14, 10+$n_column, '', 	$titulo_borde);


	$worksheet->write(17, 1, 'CREW  - IMMIGRATION '.$on_off.'SIGNERS FEE', 	$titulo);

	my $rec_line;
	my $total;
	my $head_line = 19;
    # Set the column width for columns 1, 2, 3 and 4
	
		my $queryst="";
		$queryst.=" SELECT *
		FROM nav_crw_immigration
		
		WHERE id_crw_mov =  '".$id_crw_mov."' 
		order by last_name 
		";
		$Std::Config::debugging_digikol->ShowOnDebug('query imms:  ' . $queryst . '<br>'); 
		
		$query->querymultiple($queryst);
		my $arreglo	= $query->getfilas();
		my $cant   	= $query->getcantfilas();	
		
		if ($cant > 0){
			
			$worksheet->set_column(1, 1, 25);
			$worksheet->set_column(2, 2, 20);
			$worksheet->set_column(3, 3, 20);
			$worksheet->set_column(4, 4, 20);
			$worksheet->set_column(5, 5, 20);
			$worksheet->set_column(6, 6, 20);
			$worksheet->set_column(7, 7, 10);
			$worksheet->set_column(8, 8, 10);
			$worksheet->set_column(9, 9, 10);
			if ($on_off eq 'OFF'){
				$worksheet->set_column(10, 10, 15);
			}
			$worksheet->set_column(10+$n_column, 10+$n_column, 10);
			##$worksheet->set_row($head_line, 75);
			$head_line++;
			$worksheet->write($head_line, 1, 'LAST NAME', 	$header);
			$worksheet->write($head_line, 2, 'NAME',		$header);
			$worksheet->write($head_line, 3, 'PASS #' , 		$header);
			$worksheet->write($head_line, 4, 'POSITION', 		$header);
			$worksheet->write($head_line, 5, 'DEPARTMENT', 		$header);
			$worksheet->write($head_line, 6, 'COUNTRY', 	$header);
			$worksheet->write($head_line, 7, 'DNM Fee Amount ARS Pesos', 	$header);	
			$worksheet->write($head_line, 8, 'ROE',		$header);	
			$worksheet->write($head_line, 9, 'DNM Fee amount USD',	$header);	
			if ($on_off eq 'OFF'){
				$worksheet->write($head_line, 10, 'Immigration Errand at Exit Airport USD',		$header);	 
			}
			$worksheet->write($head_line, 10+$n_column, 'Total',		$header);	
			
			
			$rec_line = $head_line + 1;	
			my $moneda = ""; 
			for (my $x=0; $x < $cant; $x++)
			{
				# Armo Linea
				
				
				
				$worksheet->write($rec_line, 1, uc(trim($arreglo->[$x]{'last_name'})), $f_text);
				$worksheet->write($rec_line, 2, uc(trim($arreglo->[$x]{'name'})), $f_text);
				$worksheet->write($rec_line, 3, uc(trim($arreglo->[$x]{'pass_number'})), $f_text);
				$worksheet->write($rec_line, 4, uc(trim($arreglo->[$x]{'position'})), $f_text);
				$worksheet->write($rec_line, 5, uc(trim($arreglo->[$x]{'department'})), $f_text);
				$worksheet->write($rec_line, 6, uc(trim($object->getCountryEn($arreglo->[$x]{'country'}))), $f_text);
				$worksheet->write($rec_line, 7, $arreglo->[$x]{'monto'}, $f_price);
				$worksheet->write($rec_line, 8, $q_rec->{'cotizacion'}, 	$f_price); 
				$worksheet->write($rec_line, 9, $arreglo->[$x]{'monto_usd'}, $f_price);
				if ($on_off eq 'OFF'){
					$worksheet->write($rec_line, 10, $arreglo->[$x]{'monto_errand_upon'}, $f_price);
				}
				my $total_fila;
				
				if ($arreglo->[$x]{'monto'}){
					$total_fila = $arreglo->[$x]{'monto'} / $q_rec->{'cotizacion'};
					$total_fila = $total_fila + $arreglo->[$x]{'monto_usd'} + $arreglo->[$x]{'monto_errand_upon'};
		
				}
				
				$worksheet->write($rec_line, 10+$n_column, $total_fila, $f_price);
				
				$total = $total + $total_fila; 
				$rec_line += 1;
			}
			
				
		} # Fin del detalle de movimientos
			

	
		$rec_line += 2;
		
		my $numero = Std::Numero->new($total);
		my $total_format =$numero->FormatoNumero('DECIMAL',2);
				
		$worksheet->write($rec_line, 9+$n_column, 'SUB TOTAL', $f_subtotal);
		$worksheet->write($rec_line, 10+$n_column, $total_format, $f_subtotal);
		$rec_line += 1;
		$worksheet->write($rec_line, 9+$n_column, 'FEDERAL TAX LAW 25.413', $f_subtotal);
		$worksheet->write($rec_line, 10+$n_column, '0.21', $f_subtotal);
		$rec_line += 1;
		
		my $numero = Std::Numero->new($total_format * 1.21);
		my $total_format =$numero->FormatoNumero('DECIMAL',2);
		
		$worksheet->write($rec_line, 9+$n_column, 'TOTAL', $f_total);
		$worksheet->write($rec_line, 10+$n_column, $total_format, $f_total);
		
	 # Fin del detalle de movimientos

	# Cierro el Archivo Excel 
	$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;


}

sub generateXlsVisas() {
	my $object			= shift;
	my $id_categoria	= shift;
	my $id_operacion	= shift;
	my $id_cliente		= shift;
	
	my $sep_campo		    = ";";
	my $sep_registro	    = "\n";
	
    
    my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "";
	
	my $query= Std::Query->new($object->{'CONEXION'});
	
	my $fechaaux	= Std::Fecha->new();

	my $queryst="";
	$queryst.=" SELECT c.id_crw_mov, o.cotizacion, p.descripcion as puerto, b.nombre as buque, ".$fechaaux->getSqlServerSelect('fecha_salida_real', 'fecha_salida_real') ."
				FROM nav_crw_mov_cab c
				JOIN isa_operaciones_cab o on c.id_operacion = o.id_operacion
				JOIN isa_operaciones_puertos op on o.id_operacion = op.id_operacion and op.parada = 1
				JOIN isa_puertos p on op.id_puerto = p.id_puerto
				JOIN isa_buques b on o.id_buque = b.id_buque
				
				where c.id_categoria = '".$id_categoria."' and c.id_operacion = '".$id_operacion."' ";
	
	my $q_rec 			= $query->queryrecord($queryst);
	my $id_crw_mov 		= $q_rec->{'id_crw_mov'};
	$Std::Config::debugging_digikol->ShowOnDebug('query cabecera:  ' . $queryst . '<br>'); 

	$file_name = "Visas_". $$ . ".xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	open F_LOG, "> ../../log/valorisation.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
    # Create a new workbook and add a worksheet
	my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

    my $workbook  = Spreadsheet::WriteExcel->new($archivo);
    my $worksheet = $workbook->add_worksheet();
	
	
	my $gris = $workbook->set_custom_color(40, 242, 242, 242);
	
	# Agrego el Encabezado
    # Create a format for the column headings
    my $header = $workbook->add_format();
    $header->set_bold();
    $header->set_size(12);
	$header->set_border(2);
	$header->set_border_color('black');
	$header->set_bg_color('silver');
	$header->set_align('center');
	$header->set_text_wrap();
	$header->set_align('vcenter');
	
    # Create a format vessel
    my $f_vessel = $workbook->add_format();
    $f_vessel->set_bold();
    $f_vessel->set_size(22);
	$f_vessel->set_top(1);


    # Create a format titulo
    my $titulo = $workbook->add_format();
    $titulo->set_bold();
    $titulo->set_size(10);

   # Create a format titulo
    my $titulo_gris = $workbook->add_format();
    $titulo_gris->set_bold();
    $titulo_gris->set_size(10);
	$titulo_gris->set_bg_color($gris);

    # Create a format titulo_borde
    my $titulo_borde_gris = $workbook->add_format();
    $titulo_borde_gris->set_bold();
    $titulo_borde_gris->set_size(10);
	$titulo_borde_gris->set_bottom(1);
	$titulo_borde_gris->set_bg_color($gris);

    # Create a format for the stock f_price_total
    my $f_price_total = $workbook->add_format();
    $f_price_total->set_size(10);
    $f_price_total->set_align('right');
    $f_price_total->set_num_format('0.00');
    $f_price_total->set_bold();
	
	
    # Create a format titulo_borde
    my $titulo_borde_gris_izq = $workbook->add_format();
    $titulo_borde_gris_izq->set_bold();
    $titulo_borde_gris_izq->set_size(10);
	$titulo_borde_gris_izq->set_bottom(1);
	$titulo_borde_gris_izq->set_bg_color($gris);
	$titulo_borde_gris_izq->set_align('left');
	
    # Create a format titulo_borde
    my $titulo_borde = $workbook->add_format();
    $titulo_borde->set_bold();
    $titulo_borde->set_size(10);
	$titulo_borde->set_bottom(1);

    # Create a format vessel_name
    my $f_vessel_name = $workbook->add_format();
    $f_vessel_name->set_bold();
    $f_vessel_name->set_size(22);
	$f_vessel_name->set_top(1);
	$f_vessel_name->set_bg_color($gris);

    # Create a format vessel_name
    my $f_vessel_next = $workbook->add_format();
    $f_vessel_next->set_bold();
    $f_vessel_next->set_size(22);
	$f_vessel_next->set_top(1);


	##$f_vessel_name->set_bg_color('silver');
	
    # Create a format for the stock price
    my $f_price_head = $workbook->add_format();
    $f_price_head->set_bold();
    $f_price_head->set_size(10);
    $f_price_head->set_align('right');
    $f_price_head->set_num_format('0.00');
	$f_price_head->set_border(2);
	$f_price_head->set_border_color('black');
	$f_price_head->set_bg_color('silver');
	
    # Create a format for the stock price
    my $f_text = $workbook->add_format();
    $f_text->set_size(10);
    $f_text->set_align('left');
	$f_text->set_border(1);
	$f_text->set_border_color('black');

    # Create a format for the f_text_center
    my $f_text_center = $workbook->add_format();
    $f_text_center->set_size(10);
    $f_text_center->set_align('center');
	$f_text_center->set_border(1);
	$f_text_center->set_border_color('black');

    # Create a format for the f_text_right
    my $f_text_right = $workbook->add_format();
    $f_text_right->set_size(10);
    $f_text_right->set_align('right');
	$f_text_right->set_border(1);
	$f_text_right->set_border_color('black');
	
    # Create a format for the stock price
    my $f_price = $workbook->add_format();
    $f_price->set_size(10);
    $f_price->set_align('right');
    $f_price->set_num_format('0.00');
	$f_price->set_border(1);
	$f_price->set_border_color('black');

 		
    # Create a format for the stock volume
    my $f_date = $workbook->add_format();
    $f_date->set_size(10);
    $f_date->set_align('left');
    $f_date->set_num_format('dd.mm.yyyy');
	$f_date->set_border(1);
	$f_date->set_border_color('black');

	my $f_department = $workbook->add_format();
	$f_department->set_size(10);
	$f_department->set_align('left');
	$f_department->set_border(1);
	$f_department->set_border_color('black');
	$f_department->set_bold();
	$f_department->set_color('white');
	$f_department->set_bg_color('black');	
	
    # Create a format subtotal
    my $f_subtotal = $workbook->add_format();
    $f_subtotal->set_size(10);
	$f_subtotal->set_align('right');

    # Create a format total
    my $f_total = $workbook->add_format();
    $f_total->set_bold();
    $f_total->set_size(11);
	$f_total->set_align('right');
	
	##$worksheet->insert_image('E1', $Std::Config::unidad_disco.'/Servidor/isa/public_html/share/grafs/logoNAV.jpg', 0, 0, 1.75, 1.5);
	$worksheet->insert_image('D1', $Std::Config::unidad_disco.'/Servidor/isa/public_html/share/grafs/logoNAVxls.png', 0, 0, 0.5, 0.5);
		
	$worksheet->write(10, 1, $q_rec->{'puerto'}.' PORT', 	$titulo);
	
	$worksheet->write(12, 1, 'VESSEL:', 	$f_vessel);
	$worksheet->write(12, 2, $q_rec->{'buque'}, 	$f_vessel_name);
	$worksheet->write(12, 3, '', 	$f_vessel_name);
	$worksheet->write(12, 4, '', 	$f_vessel_next);
	$worksheet->write(12, 5, '', 	$f_vessel_next);
	$worksheet->write(12, 6, '', 	$f_vessel_next);
	$worksheet->write(12, 7, '', 	$f_vessel_next);
	$worksheet->write(13, 1, 'SAILED:', 	$titulo);
	$worksheet->write(13, 2, $q_rec->{'fecha_salida_real'}, 	$titulo_gris);
	$worksheet->write(13, 3, '', 	$titulo_gris);
	$worksheet->write(14, 1, 'RATE OF EXCHANGE:', 	$titulo_borde);
	$worksheet->write(14, 2, $q_rec->{'cotizacion'}, 	$titulo_borde_gris_izq);
	$worksheet->write(14, 3, '', 	$titulo_borde_gris);
	$worksheet->write(14, 4, '', 	$titulo_borde);
	$worksheet->write(14, 5, '', 	$titulo_borde);
	$worksheet->write(14, 6, '', 	$titulo_borde);
	$worksheet->write(14, 7, '', 	$titulo_borde);



	$worksheet->write(17, 1, 'CREW  - VISAS', 	$titulo);

	my $rec_line;
	my $total;
	my $head_line = 19;
	
	
	
	

		
		my $queryst="";
		$queryst.=" SELECT *
		FROM nav_crw_visas
		
		WHERE id_crw_mov =  '".$id_crw_mov."' 
		order by last_name
		";
		$Std::Config::debugging_digikol->ShowOnDebug('query visa:  ' . $queryst . '<br>'); 
		
		my $query		= Std::Query->new($object->{'CONEXION'});
		$query->querymultiple($queryst);
		my $arreglo	= $query->getfilas();
		my $cant   	= $query->getcantfilas();	
			
		if ($cant > 0){
			
			# Set the column width for columns 1, 2, 3 and 4
			$worksheet->set_column(1, 1, 25);
			$worksheet->set_column(2, 2, 25);
			$worksheet->set_column(3, 3, 20);
			$worksheet->set_column(4, 4, 20);
			$worksheet->set_column(5, 5, 20);
			$worksheet->set_column(6, 6, 20);
			$worksheet->set_column(7, 7, 15);
		
			$head_line++;
		
			$worksheet->write($head_line, 1, 'LAST NAME', 	$header);
			$worksheet->write($head_line, 2, 'NAME',		$header);
			$worksheet->write($head_line, 3, 'PASS #' , 		$header);
			$worksheet->write($head_line, 4, 'POSITION', 		$header);
			$worksheet->write($head_line, 5, 'DEPARTMENT', 		$header);
			$worksheet->write($head_line, 6, 'COUNTRY', 	$header);
			$worksheet->write($head_line, 7, 'Amount USD', 	$header);	
			
			
			$rec_line = $head_line + 1;	
			my $moneda = ""; 
			my $total;
			for (my $x=0; $x < $cant; $x++)
			{
				# Armo Linea
				
				$worksheet->write($rec_line, 1, uc(trim($arreglo->[$x]{'last_name'})), $f_text);
				$worksheet->write($rec_line, 2, uc(trim($arreglo->[$x]{'name'})), $f_text);
				$worksheet->write($rec_line, 3, uc(trim($arreglo->[$x]{'pass_number'})), $f_text);
				$worksheet->write($rec_line, 4, uc(trim($arreglo->[$x]{'position'})), $f_text);
				$worksheet->write($rec_line, 5, uc(trim($arreglo->[$x]{'department'})), $f_text);
				$worksheet->write($rec_line, 6, uc(trim($object->getCountryEn($arreglo->[$x]{'country'}))), $f_text);
				$worksheet->write($rec_line, 7, $arreglo->[$x]{'monto_usd'}, $f_price);
		
				
				my $total_fila;
				
				if ($arreglo->[$x]{'monto_usd'}){
					$total_fila = $arreglo->[$x]{'monto_usd'};
				}
				
				
				$total = $total + $total_fila; 
				$rec_line += 1;
				
			
			} # Fin del detalle de movimientos
				
				$rec_line += 2;
				
				$head_line = $rec_line + 1;
	
				my $numero = Std::Numero->new($total);
				my $total_format =$numero->FormatoNumero('DECIMAL',2);
				
				$worksheet->write($rec_line, 6, 'SUB TOTAL', $f_subtotal);
				$worksheet->write($rec_line, 7, $total_format, $f_subtotal);
				$rec_line += 1;
				$worksheet->write($rec_line, 6, 'FEDERAL TAX LAW 25.413', $f_subtotal);
				$worksheet->write($rec_line, 7, '0.21', $f_subtotal);
				$rec_line += 1;
				
				my $numero = Std::Numero->new($total_format * 1.21);
				my $total_format =$numero->FormatoNumero('DECIMAL',2);
	
				$worksheet->write($rec_line, 6, 'TOTAL', $f_total);
				$worksheet->write($rec_line, 7, $total_format, $f_total);
	
		}
	
	
	

		
	
	# Cierro el Archivo Excel 
	$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;


}

sub generateXlsTrf() {
	my $object			= shift;
	my $id_categoria	= shift;
	my $id_operacion	= shift;
	my $id_cliente		= shift;
	
	my $sep_campo		    = ";";
	my $sep_registro	    = "\n";
	
    
    my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "";
	
	my $query= Std::Query->new($object->{'CONEXION'});
	
	my $on_off = '';
	
	if ($id_categoria eq '5'){
		$on_off = 'OFF';
	} elsif ($id_categoria eq '4'){
		$on_off = 'ON';
	}
	
	my $fechaaux	= Std::Fecha->new();

	my $queryst="";
	$queryst.=" SELECT c.id_crw_mov, o.cotizacion, p.descripcion as puerto, b.nombre as buque, ".$fechaaux->getSqlServerSelect('fecha_salida_real', 'fecha_salida_real') ."
				FROM nav_crw_mov_cab c
				JOIN isa_operaciones_cab o on c.id_operacion = o.id_operacion
				JOIN isa_operaciones_puertos op on o.id_operacion = op.id_operacion and op.parada = 1
				JOIN isa_puertos p on op.id_puerto = p.id_puerto
				JOIN isa_buques b on o.id_buque = b.id_buque
				
				where c.id_categoria = '".$id_categoria."' and c.id_operacion = '".$id_operacion."' ";
	
	my $q_rec 			= $query->queryrecord($queryst);
	my $id_crw_mov 		= $q_rec->{'id_crw_mov'};
	$Std::Config::debugging_digikol->ShowOnDebug('query cabecera:  ' . $queryst . '<br>'); 

	
	$file_name = "Trf".$on_off."_". $$ . ".xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	open F_LOG, "> ../../log/valorisation.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
    # Create a new workbook and add a worksheet
	my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

    my $workbook  = Spreadsheet::WriteExcel->new($archivo);
    my $worksheet = $workbook->add_worksheet();
	
	
	my $gris = $workbook->set_custom_color(40, 242, 242, 242);
	
	# Agrego el Encabezado
    # Create a format for the column headings
    my $header = $workbook->add_format();
    $header->set_bold();
    $header->set_size(12);
	$header->set_border(2);
	$header->set_border_color('black');
	$header->set_bg_color('silver');
	$header->set_align('center');
	$header->set_text_wrap();
	$header->set_align('vcenter');
	
    # Create a format vessel
    my $f_vessel = $workbook->add_format();
    $f_vessel->set_bold();
    $f_vessel->set_size(22);
	$f_vessel->set_top(1);


    # Create a format titulo
    my $titulo = $workbook->add_format();
    $titulo->set_bold();
    $titulo->set_size(10);

   # Create a format titulo
    my $titulo_gris = $workbook->add_format();
    $titulo_gris->set_bold();
    $titulo_gris->set_size(10);
	$titulo_gris->set_bg_color($gris);

    # Create a format for the stock f_price_total
    my $f_price_total = $workbook->add_format();
    $f_price_total->set_size(10);
    $f_price_total->set_align('right');
    $f_price_total->set_num_format('0.00');
    $f_price_total->set_bold();
	
	
    # Create a format titulo_borde
    my $titulo_borde_gris = $workbook->add_format();
    $titulo_borde_gris->set_bold();
    $titulo_borde_gris->set_size(10);
	$titulo_borde_gris->set_bottom(1);
	$titulo_borde_gris->set_bg_color($gris);

    # Create a format titulo_borde
    my $titulo_borde_gris_izq = $workbook->add_format();
    $titulo_borde_gris_izq->set_bold();
    $titulo_borde_gris_izq->set_size(10);
	$titulo_borde_gris_izq->set_bottom(1);
	$titulo_borde_gris_izq->set_bg_color($gris);
	$titulo_borde_gris_izq->set_align('left');
	
    # Create a format titulo_borde
    my $titulo_borde = $workbook->add_format();
    $titulo_borde->set_bold();
    $titulo_borde->set_size(10);
	$titulo_borde->set_bottom(1);

    # Create a format vessel_name
    my $f_vessel_name = $workbook->add_format();
    $f_vessel_name->set_bold();
    $f_vessel_name->set_size(22);
	$f_vessel_name->set_top(1);
	$f_vessel_name->set_bg_color($gris);

    # Create a format vessel_name
    my $f_vessel_next = $workbook->add_format();
    $f_vessel_next->set_bold();
    $f_vessel_next->set_size(22);
	$f_vessel_next->set_top(1);


	##$f_vessel_name->set_bg_color('silver');
	
    # Create a format for the stock price
    my $f_price_head = $workbook->add_format();
    $f_price_head->set_bold();
    $f_price_head->set_size(10);
    $f_price_head->set_align('right');
    $f_price_head->set_num_format('0.00');
	$f_price_head->set_border(2);
	$f_price_head->set_border_color('black');
	$f_price_head->set_bg_color('silver');
	
    # Create a format for the stock price
    my $f_text = $workbook->add_format();
    $f_text->set_size(10);
    $f_text->set_align('left');
	$f_text->set_border(1);
	$f_text->set_border_color('black');

    # Create a format for the f_text_center
    my $f_text_center = $workbook->add_format();
    $f_text_center->set_size(10);
    $f_text_center->set_align('center');
	$f_text_center->set_border(1);
	$f_text_center->set_border_color('black');

    # Create a format for the f_text_right
    my $f_text_right = $workbook->add_format();
    $f_text_right->set_size(10);
    $f_text_right->set_align('right');
	$f_text_right->set_border(1);
	$f_text_right->set_border_color('black');
	
    # Create a format for the stock price
    my $f_price = $workbook->add_format();
    $f_price->set_size(10);
    $f_price->set_align('right');
    $f_price->set_num_format('0.00');
	$f_price->set_border(1);
	$f_price->set_border_color('black');

 		
    # Create a format for the stock volume
    my $f_date = $workbook->add_format();
    $f_date->set_size(10);
    $f_date->set_align('left');
    $f_date->set_num_format('dd.mm.yyyy');
	$f_date->set_border(1);
	$f_date->set_border_color('black');

	my $f_department = $workbook->add_format();
	$f_department->set_size(10);
	$f_department->set_align('left');
	$f_department->set_border(1);
	$f_department->set_border_color('black');
	$f_department->set_bold();
	$f_department->set_color('white');
	$f_department->set_bg_color('black');
	
    # Create a format subtotal
    my $f_subtotal = $workbook->add_format();
    $f_subtotal->set_size(10);
	$f_subtotal->set_align('right');

    # Create a format total
    my $f_total = $workbook->add_format();
    $f_total->set_bold();
    $f_total->set_size(11);
	$f_total->set_align('right');	
	
	##$worksheet->insert_image('E1', $Std::Config::unidad_disco.'/Servidor/isa/public_html/share/grafs/logoNAV.jpg', 0, 0, 1.75, 1.5);
	$worksheet->insert_image('G1', $Std::Config::unidad_disco.'/Servidor/isa/public_html/share/grafs/logoNAVxls.png', 0, 0, 0.5, 0.5);
		
	$worksheet->write(10, 1, $q_rec->{'puerto'}.' PORT', 	$titulo);
	
	$worksheet->write(12, 1, 'VESSEL:', 	$f_vessel);
	$worksheet->write(12, 2, $q_rec->{'buque'}, 	$f_vessel_name);
	$worksheet->write(12, 3, '', 	$f_vessel_name);
	$worksheet->write(12, 4, '', 	$f_vessel_next);
	$worksheet->write(12, 5, '', 	$f_vessel_next);
	$worksheet->write(12, 6, '', 	$f_vessel_next);
	$worksheet->write(12, 7, '', 	$f_vessel_next);
	$worksheet->write(12, 8, '', 	$f_vessel_next);
	$worksheet->write(12, 9, '', 	$f_vessel_next);
	$worksheet->write(12, 10, '', 	$f_vessel_next);
	$worksheet->write(12, 11, '', 	$f_vessel_next);
	$worksheet->write(12, 12, '', 	$f_vessel_next);
	$worksheet->write(12, 13, '', 	$f_vessel_next);
	$worksheet->write(13, 1, 'SAILED:', 	$titulo);
	$worksheet->write(13, 2, $q_rec->{'fecha_salida_real'}, 	$titulo_gris);
	$worksheet->write(13, 3, '', 	$titulo_gris);
	$worksheet->write(14, 1, 'RATE OF EXCHANGE:', 	$titulo_borde);
	$worksheet->write(14, 2, $q_rec->{'cotizacion'}, 	$titulo_borde_gris_izq);
	$worksheet->write(14, 3, '', 	$titulo_borde_gris);
	$worksheet->write(14, 4, '', 	$titulo_borde);
	$worksheet->write(14, 5, '', 	$titulo_borde);
	$worksheet->write(14, 6, '', 	$titulo_borde);
	$worksheet->write(14, 7, '', 	$titulo_borde);
	$worksheet->write(14, 8, '', 	$titulo_borde);
	$worksheet->write(14, 9, '', 	$titulo_borde);
	$worksheet->write(14, 10, '', 	$titulo_borde);
	$worksheet->write(14, 11, '', 	$titulo_borde);
	$worksheet->write(14, 12, '', 	$titulo_borde);
	$worksheet->write(14, 13, '', 	$titulo_borde);
	$worksheet->write(14, 14, '', 	$titulo_borde);


	$worksheet->write(17, 1, 'CREW  - TRANSFERES FOR '.$on_off.'SIGNERS', 	$titulo);



	my $rec_line;
	my $total;
	my $head_line = 20;
	

	my $q_category="";
	$q_category.=" SELECT distinct id_client, cdc.id_department_category, dc.department_category
				FROM nav_clients_departments_categories cdc
				left join nav_department_categories dc on dc.id_department_category = cdc.id_department_category
				where id_client = '".$id_cliente."' and cdc.id_department_category <> '4' --department distinto de others, asi despues todo lo que no entra en una categoria lo pongo aparte al final
	";
	$Std::Config::debugging_digikol->ShowOnDebug('query categories:  ' . $q_category . '<br>'); 
	
	my $query		= Std::Query->new($object->{'CONEXION'});
	$query->querymultiple($q_category);
	my $arreglo_cat	= $query->getfilas();
	my $cant_cat   	= $query->getcantfilas();	
	
	for (my $x_cat=0; $x_cat < $cant_cat; $x_cat++)
	{


		my $queryst="";
		$queryst.=" SELECT *
		FROM nav_crw_trf
		
		WHERE id_crw_mov =  '".$id_crw_mov."' and TRIM(UPPER(department)) in (select TRIM(UPPER(department)) from nav_clients_departments_categories where id_client = '".$id_cliente."' and id_department_category = '".$arreglo_cat->[$x_cat]{'id_department_category'}."' )
		order by trip_number, last_name
		";
		$Std::Config::debugging_digikol->ShowOnDebug('query trf:  ' . $queryst . '<br>'); 
		
		my $query		= Std::Query->new($object->{'CONEXION'});
		$query->querymultiple($queryst);
		my $arreglo	= $query->getfilas();
		my $cant   	= $query->getcantfilas();	
		
		if ($cant > 0){
		
			$worksheet->write($head_line, 1, 'DEP. '.$arreglo_cat->[$x_cat]{'department_category'}, 	$f_department);
			# Set the column width for columns 1, 2, 3 and 4
			$worksheet->set_column(1, 1, 25);
			$worksheet->set_column(2, 2, 25);
			$worksheet->set_column(3, 3, 20);
			$worksheet->set_column(4, 4, 20);
			$worksheet->set_column(5, 5, 20);
			$worksheet->set_column(6, 6, 20);
			$worksheet->set_column(7, 7, 20);
			$worksheet->set_column(8, 8, 20);
			$worksheet->set_column(9, 9, 20);
			$worksheet->set_column(10, 10, 20);
			$worksheet->set_column(11, 11, 20);
			$worksheet->set_column(12, 12, 40);
			$worksheet->set_column(13, 13, 20);
			$worksheet->set_column(14, 14, 10);
		
			$head_line++;

			$worksheet->write($head_line, 1, 'LAST NAME', 	$header);
			$worksheet->write($head_line, 2, 'NAME',		$header);
			$worksheet->write($head_line, 3, 'PASS #' , 	$header);
			$worksheet->write($head_line, 4, 'POSITION', 	$header);
			$worksheet->write($head_line, 5, 'DEPARTMENT', 	$header);
			$worksheet->write($head_line, 6, 'PORT', 	$header);
			$worksheet->write($head_line, 7, 'DATE', 	$header);
			$worksheet->write($head_line, 8, 'H. PICK UP', 	$header);
			$worksheet->write($head_line, 9, 'ROUTE', 	$header);
			$worksheet->write($head_line, 10, 'QTY PAX', 	$header);
			$worksheet->write($head_line, 11, 'TRIP #', 	$header);
			$worksheet->write($head_line, 12, 'OPERATOR', 	$header);
			$worksheet->write($head_line, 13, 'DELAY', 	$header);
			$worksheet->write($head_line, 14, 'Amount USD', 	$header);
				
				
			$rec_line = $head_line + 1;	
			my $moneda = ""; 
			my $total;
			for (my $x=0; $x < $cant; $x++)
			{
				# Armo Linea
				
				$worksheet->write($rec_line, 1, uc(trim($arreglo->[$x]{'last_name'})), $f_text);
				$worksheet->write($rec_line, 2, uc(trim($arreglo->[$x]{'name'})), $f_text);
				$worksheet->write($rec_line, 3, uc(trim($arreglo->[$x]{'pass_number'})), $f_text);
				$worksheet->write($rec_line, 4, uc(trim($arreglo->[$x]{'position'})), $f_text);
				$worksheet->write($rec_line, 5, uc(trim($arreglo->[$x]{'department'})), $f_text);
				$worksheet->write($rec_line, 6, uc(trim($arreglo->[$x]{'port'})), $f_text_center);
				$worksheet->write($rec_line, 7, $arreglo->[$x]{'fecha'}, $f_text_center);
				$worksheet->write($rec_line, 8, $arreglo->[$x]{'h_pick_up'}, $f_text_center);
				$worksheet->write($rec_line, 9, uc(trim($arreglo->[$x]{'route'})), $f_text);
				$worksheet->write($rec_line, 10, uc(trim($arreglo->[$x]{'qty_pax'})), $f_text_center);
				$worksheet->write($rec_line, 11, uc(trim($arreglo->[$x]{'trip_number'})), $f_text_center);
				$worksheet->write($rec_line, 12, uc(trim($arreglo->[$x]{'operador'})), $f_text_center);
				$worksheet->write($rec_line, 13, uc(trim($arreglo->[$x]{'delay'})), $f_text_center);
				$worksheet->write($rec_line, 14, $arreglo->[$x]{'monto_usd'}, $f_price);
		
				
				my $total_fila;
				
				if ($arreglo->[$x]{'monto_usd'}){
					$total_fila = $arreglo->[$x]{'monto_usd'};
				}
				
				
				$total = $total + $total_fila; 
				$rec_line += 1;
			} # Fin del detalle de movimientos
				
				$rec_line += 2;
		
				my $numero = Std::Numero->new($total);
				my $total_format =$numero->FormatoNumero('DECIMAL',2);
				
				$worksheet->write($rec_line, 13, 'SUB TOTAL', $f_subtotal);
				$worksheet->write($rec_line, 14, $total_format, $f_subtotal);
				$rec_line += 1;
				$worksheet->write($rec_line, 13, 'FEDERAL TAX LAW 25.413', $f_subtotal);
				$worksheet->write($rec_line, 14, '0.21', $f_subtotal);
				$rec_line += 1;
				
				my $numero = Std::Numero->new($total_format * 1.21);
				my $total_format =$numero->FormatoNumero('DECIMAL',2);
	
				$worksheet->write($rec_line, 13, 'TOTAL', $f_total);
				$worksheet->write($rec_line, 14, $total_format, $f_total);
				
				$head_line = $rec_line + 1;
		
		}
	}
	
	my $queryst="";
	$queryst.=" SELECT *
	FROM nav_crw_trf
	
	WHERE id_crw_mov =  '".$id_crw_mov."' and TRIM(UPPER(department)) not in (select TRIM(UPPER(department)) from nav_clients_departments_categories where id_client = '".$id_cliente."'  )
	order by trip_number, last_name
	";
	$Std::Config::debugging_digikol->ShowOnDebug('query trf:  ' . $queryst . '<br>'); 
	
	my $query		= Std::Query->new($object->{'CONEXION'});
	$query->querymultiple($queryst);
	my $arreglo	= $query->getfilas();
	my $cant   	= $query->getcantfilas();	
	
	if ($cant > 0){
	
		if ($cant_cat > 0){
			$worksheet->write($head_line, 1, 'DEP. OTHERS', 	$f_department);
		}
		# Set the column width for columns 1, 2, 3 and 4
		$worksheet->set_column(1, 1, 25);
		$worksheet->set_column(2, 2, 25);
		$worksheet->set_column(3, 3, 20);
		$worksheet->set_column(4, 4, 20);
		$worksheet->set_column(5, 5, 20);
		$worksheet->set_column(6, 6, 20);
		$worksheet->set_column(7, 7, 20);
		$worksheet->set_column(8, 8, 20);
		$worksheet->set_column(9, 9, 20);
		$worksheet->set_column(10, 10, 20);
		$worksheet->set_column(11, 11, 20);
		$worksheet->set_column(12, 12, 40);
		$worksheet->set_column(13, 13, 20);
		$worksheet->set_column(14, 14, 10);
	
		$head_line++;

		$worksheet->write($head_line, 1, 'LAST NAME', 	$header);
		$worksheet->write($head_line, 2, 'NAME',		$header);
		$worksheet->write($head_line, 3, 'PASS #' , 	$header);
		$worksheet->write($head_line, 4, 'POSITION', 	$header);
		$worksheet->write($head_line, 5, 'DEPARTMENT', 	$header);
		$worksheet->write($head_line, 6, 'PORT', 	$header);
		$worksheet->write($head_line, 7, 'DATE', 	$header);
		$worksheet->write($head_line, 8, 'H. PICK UP', 	$header);
		$worksheet->write($head_line, 9, 'ROUTE', 	$header);
		$worksheet->write($head_line, 10, 'QTY PAX', 	$header);
		$worksheet->write($head_line, 11, 'TRIP #', 	$header);
		$worksheet->write($head_line, 12, 'OPERATOR', 	$header);
		$worksheet->write($head_line, 13, 'DELAY', 	$header);
		$worksheet->write($head_line, 14, 'Amount USD', 	$header);
			
			
		$rec_line = $head_line + 1;	
		my $moneda = ""; 
		my $total;
		for (my $x=0; $x < $cant; $x++)
		{
			# Armo Linea
			
			$worksheet->write($rec_line, 1, uc(trim($arreglo->[$x]{'last_name'})), $f_text);
			$worksheet->write($rec_line, 2, uc(trim($arreglo->[$x]{'name'})), $f_text);
			$worksheet->write($rec_line, 3, uc(trim($arreglo->[$x]{'pass_number'})), $f_text);
			$worksheet->write($rec_line, 4, uc(trim($arreglo->[$x]{'position'})), $f_text);
			$worksheet->write($rec_line, 5, uc(trim($arreglo->[$x]{'department'})), $f_text);
			$worksheet->write($rec_line, 6, uc(trim($arreglo->[$x]{'port'})), $f_text_center);
			$worksheet->write($rec_line, 7, $arreglo->[$x]{'fecha'}, $f_text_center);
			$worksheet->write($rec_line, 8, $arreglo->[$x]{'h_pick_up'}, $f_text_center);
			$worksheet->write($rec_line, 9, uc(trim($arreglo->[$x]{'route'})), $f_text);
			$worksheet->write($rec_line, 10, uc(trim($arreglo->[$x]{'qty_pax'})), $f_text_center);
			$worksheet->write($rec_line, 11, uc(trim($arreglo->[$x]{'trip_number'})), $f_text_center);
			$worksheet->write($rec_line, 12, uc(trim($arreglo->[$x]{'operador'})), $f_text_center);
			$worksheet->write($rec_line, 13, uc(trim($arreglo->[$x]{'delay'})), $f_text_center);
			$worksheet->write($rec_line, 14, $arreglo->[$x]{'monto_usd'}, $f_price);
	
			
			my $total_fila;
			
			if ($arreglo->[$x]{'monto_usd'}){
				$total_fila = $arreglo->[$x]{'monto_usd'};
			}
			
			
			$total = $total + $total_fila; 
			$rec_line += 1;
		} # Fin del detalle de movimientos
			
			$rec_line += 2;
	
			my $numero = Std::Numero->new($total);
			my $total_format =$numero->FormatoNumero('DECIMAL',2);
			
			$worksheet->write($rec_line, 13, 'SUB TOTAL', $f_subtotal);
			$worksheet->write($rec_line, 14, $total_format, $f_subtotal);
			$rec_line += 1;
			$worksheet->write($rec_line, 13, 'FEDERAL TAX LAW 25.413', $f_subtotal);
			$worksheet->write($rec_line, 14, '0.21', $f_subtotal);
			$rec_line += 1;
			
			my $numero = Std::Numero->new($total_format * 1.21);
			my $total_format =$numero->FormatoNumero('DECIMAL',2);
			
			$worksheet->write($rec_line, 13, 'TOTAL', $f_total);
			$worksheet->write($rec_line, 14, $total_format, $f_total);
			
			$head_line = $rec_line + 1;
	
	}

	# Cierro el Archivo Excel 
	$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;


}

sub generateXlsHtl() {
	my $object			= shift;
	my $id_categoria	= shift;
	my $id_operacion	= shift;
	my $id_cliente		= shift;
	
	my $sep_campo		    = ";";
	my $sep_registro	    = "\n";
	
    
    my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "";
	
	my $query= Std::Query->new($object->{'CONEXION'});
	
	my $on_off = '';
	
	if ($id_categoria eq '7'){
		$on_off = 'OFF';
	} elsif ($id_categoria eq '6'){
		$on_off = 'ON';
	}
	
	my $fechaaux	= Std::Fecha->new();

	my $queryst="";
	$queryst.=" SELECT c.id_crw_mov, o.cotizacion, p.descripcion as puerto, b.nombre as buque, ".$fechaaux->getSqlServerSelect('fecha_salida_real', 'fecha_salida_real') ."
				FROM nav_crw_mov_cab c
				JOIN isa_operaciones_cab o on c.id_operacion = o.id_operacion
				JOIN isa_operaciones_puertos op on o.id_operacion = op.id_operacion and op.parada = 1
				JOIN isa_puertos p on op.id_puerto = p.id_puerto
				JOIN isa_buques b on o.id_buque = b.id_buque
				
				where c.id_categoria = '".$id_categoria."' and c.id_operacion = '".$id_operacion."' ";
	
	my $q_rec 			= $query->queryrecord($queryst);
	my $id_crw_mov 		= $q_rec->{'id_crw_mov'};
	$Std::Config::debugging_digikol->ShowOnDebug('query cabecera:  ' . $queryst . '<br>'); 

	
	$file_name = "Hotel".$on_off."_". $$ . ".xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	open F_LOG, "> ../../log/valorisation.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
    # Create a new workbook and add a worksheet
	my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

    my $workbook  = Spreadsheet::WriteExcel->new($archivo);
    my $worksheet = $workbook->add_worksheet();
	
	
	my $gris = $workbook->set_custom_color(40, 242, 242, 242);
	
	# Agrego el Encabezado
    # Create a format for the column headings
    my $header = $workbook->add_format();
    $header->set_bold();
    $header->set_size(12);
	$header->set_border(2);
	$header->set_border_color('black');
	$header->set_bg_color('silver');
	$header->set_align('center');
	$header->set_text_wrap();
	$header->set_align('vcenter');

    # Create a format vessel
    my $f_vessel = $workbook->add_format();
    $f_vessel->set_bold();
    $f_vessel->set_size(22);
	$f_vessel->set_top(1);

    # Create a format for the stock f_price_total
    my $f_price_total = $workbook->add_format();
    $f_price_total->set_size(10);
    $f_price_total->set_align('right');
    $f_price_total->set_num_format('0.00');
    $f_price_total->set_bold();
	
	

    # Create a format titulo
    my $titulo = $workbook->add_format();
    $titulo->set_bold();
    $titulo->set_size(10);

   # Create a format titulo
    my $titulo_gris = $workbook->add_format();
    $titulo_gris->set_bold();
    $titulo_gris->set_size(10);
	$titulo_gris->set_bg_color($gris);

    # Create a format titulo_borde
    my $titulo_borde_gris = $workbook->add_format();
    $titulo_borde_gris->set_bold();
    $titulo_borde_gris->set_size(10);
	$titulo_borde_gris->set_bottom(1);
	$titulo_borde_gris->set_bg_color($gris);

    # Create a format titulo_borde
    my $titulo_borde_gris_izq = $workbook->add_format();
    $titulo_borde_gris_izq->set_bold();
    $titulo_borde_gris_izq->set_size(10);
	$titulo_borde_gris_izq->set_bottom(1);
	$titulo_borde_gris_izq->set_bg_color($gris);
	$titulo_borde_gris_izq->set_align('left');
	
    # Create a format titulo_borde
    my $titulo_borde = $workbook->add_format();
    $titulo_borde->set_bold();
    $titulo_borde->set_size(10);
	$titulo_borde->set_bottom(1);

    # Create a format vessel_name
    my $f_vessel_name = $workbook->add_format();
    $f_vessel_name->set_bold();
    $f_vessel_name->set_size(22);
	$f_vessel_name->set_top(1);
	$f_vessel_name->set_bg_color($gris);

    # Create a format vessel_name
    my $f_vessel_next = $workbook->add_format();
    $f_vessel_next->set_bold();
    $f_vessel_next->set_size(22);
	$f_vessel_next->set_top(1);

    # Create a format subtotal
    my $f_subtotal = $workbook->add_format();
    $f_subtotal->set_size(10);
	$f_subtotal->set_align('right');

    # Create a format total
    my $f_total = $workbook->add_format();
    $f_total->set_bold();
    $f_total->set_size(11);
	$f_total->set_align('right');

	##$f_vessel_name->set_bg_color('silver');
	
    # Create a format for the stock price
    my $f_price_head = $workbook->add_format();
    $f_price_head->set_bold();
    $f_price_head->set_size(10);
    $f_price_head->set_align('right');
    $f_price_head->set_num_format('0.00');
	$f_price_head->set_border(2);
	$f_price_head->set_border_color('black');
	$f_price_head->set_bg_color('silver');
	
    # Create a format for the stock price
    my $f_text = $workbook->add_format();
    $f_text->set_size(10);
    $f_text->set_align('left');
	$f_text->set_border(1);
	$f_text->set_border_color('black');

    # Create a format for the f_text_center
    my $f_text_center = $workbook->add_format();
    $f_text_center->set_size(10);
    $f_text_center->set_align('center');
	$f_text_center->set_border(1);
	$f_text_center->set_border_color('black');

    # Create a format for the f_text_right
    my $f_text_right = $workbook->add_format();
    $f_text_right->set_size(10);
    $f_text_right->set_align('right');
	$f_text_right->set_border(1);
	$f_text_right->set_border_color('black');
	
    # Create a format for the stock price
    my $f_price = $workbook->add_format();
    $f_price->set_size(10);
    $f_price->set_align('right');
    $f_price->set_num_format('0.00');
	$f_price->set_border(1);
	$f_price->set_border_color('black');

 		
    # Create a format for the stock volume
    my $f_date = $workbook->add_format();
    $f_date->set_size(10);
    $f_date->set_align('left');
    $f_date->set_num_format('dd.mm.yyyy');
	$f_date->set_border(1);
	$f_date->set_border_color('black');
	
	my $f_department = $workbook->add_format();
	$f_department->set_size(10);
	$f_department->set_align('left');
	$f_department->set_border(1);
	$f_department->set_border_color('black');
	$f_department->set_bold();
	$f_department->set_color('white');
	$f_department->set_bg_color('black');
	
	
	##$worksheet->insert_image('E1', $Std::Config::unidad_disco.'/Servidor/isa/public_html/share/grafs/logoNAV.jpg', 0, 0, 1.75, 1.5);
	$worksheet->insert_image('G1', $Std::Config::unidad_disco.'/Servidor/isa/public_html/share/grafs/logoNAVxls.png', 0, 0, 0.5, 0.5);
		
	$worksheet->write(10, 1, $q_rec->{'puerto'}.' PORT', 	$titulo);
	
	$worksheet->write(12, 1, 'VESSEL:', 	$f_vessel);
	$worksheet->write(12, 2, $q_rec->{'buque'}, 	$f_vessel_name);
	$worksheet->write(12, 3, '', 	$f_vessel_name);
	$worksheet->write(12, 4, '', 	$f_vessel_next);
	$worksheet->write(12, 5, '', 	$f_vessel_next);
	$worksheet->write(12, 6, '', 	$f_vessel_next);
	$worksheet->write(12, 7, '', 	$f_vessel_next);
	$worksheet->write(12, 8, '', 	$f_vessel_next);
	$worksheet->write(12, 9, '', 	$f_vessel_next);
	$worksheet->write(12, 10, '', 	$f_vessel_next);
	$worksheet->write(12, 11, '', 	$f_vessel_next);
	$worksheet->write(12, 12, '', 	$f_vessel_next);
	$worksheet->write(12, 13, '', 	$f_vessel_next);
	$worksheet->write(12, 14, '', 	$f_vessel_next);
	$worksheet->write(12, 15, '', 	$f_vessel_next);
	$worksheet->write(12, 16, '', 	$f_vessel_next);
	$worksheet->write(12, 17, '', 	$f_vessel_next);
	$worksheet->write(12, 18, '', 	$f_vessel_next);
	$worksheet->write(12, 19, '', 	$f_vessel_next);
	$worksheet->write(13, 1, 'SAILED:', 	$titulo);
	$worksheet->write(13, 2, $q_rec->{'fecha_salida_real'}, 	$titulo_gris);
	$worksheet->write(13, 3, '', 	$titulo_gris);
	$worksheet->write(14, 1, 'RATE OF EXCHANGE:', 	$titulo_borde);
	$worksheet->write(14, 2, $q_rec->{'cotizacion'}, 	$titulo_borde_gris_izq);
	$worksheet->write(14, 3, '', 	$titulo_borde_gris);
	$worksheet->write(14, 4, '', 	$titulo_borde);
	$worksheet->write(14, 5, '', 	$titulo_borde);
	$worksheet->write(14, 6, '', 	$titulo_borde);
	$worksheet->write(14, 7, '', 	$titulo_borde);
	$worksheet->write(14, 8, '', 	$titulo_borde);
	$worksheet->write(14, 9, '', 	$titulo_borde);
	$worksheet->write(14, 10, '', 	$titulo_borde);
	$worksheet->write(14, 11, '', 	$titulo_borde);
	$worksheet->write(14, 12, '', 	$titulo_borde);
	$worksheet->write(14, 13, '', 	$titulo_borde);
	$worksheet->write(14, 14, '', 	$titulo_borde);
	$worksheet->write(14, 15, '', 	$titulo_borde);
	$worksheet->write(14, 16, '', 	$titulo_borde);
	$worksheet->write(14, 17, '', 	$titulo_borde);
	$worksheet->write(14, 18, '', 	$titulo_borde);
	$worksheet->write(14, 19, '', 	$titulo_borde);


	$worksheet->write(17, 1, 'CREW  - HOTEL FOR '.$on_off.'SIGNERS', 	$titulo);

	my $rec_line;
	my $total;
	my $head_line = 20;
	
	
	my $q_category="";
	$q_category.=" SELECT distinct id_client, cdc.id_department_category, dc.department_category
				FROM nav_clients_departments_categories cdc
				left join nav_department_categories dc on dc.id_department_category = cdc.id_department_category
				where id_client = '".$id_cliente."' and cdc.id_department_category <> '4' --department distinto de others, asi despues todo lo que no entra en una categoria lo pongo aparte al final
	";
	$Std::Config::debugging_digikol->ShowOnDebug('query categories:  ' . $q_category . '<br>'); 
	
	my $query		= Std::Query->new($object->{'CONEXION'});
	$query->querymultiple($q_category);
	my $arreglo_cat	= $query->getfilas();
	my $cant_cat   	= $query->getcantfilas();	
	
	for (my $x_cat=0; $x_cat < $cant_cat; $x_cat++)
	{

		
		my $queryst="";
		$queryst.=" SELECT *
		FROM nav_crw_hotel
		
		WHERE id_crw_mov =  '".$id_crw_mov."' and TRIM(UPPER(department)) in (select TRIM(UPPER(department)) from nav_clients_departments_categories where id_client = '".$id_cliente."' and id_department_category = '".$arreglo_cat->[$x_cat]{'id_department_category'}."' )
		
		order by room_number, last_name
		
		";
		
		$Std::Config::debugging_digikol->ShowOnDebug('query hotel:  ' . $queryst . '<br>'); 
		
		my $query		= Std::Query->new($object->{'CONEXION'});
		$query->querymultiple($queryst);
		my $arreglo	= $query->getfilas();
		my $cant   	= $query->getcantfilas();	
	
		if ($cant > 0){
	
			$worksheet->write($head_line, 1, 'DEP. '.$arreglo_cat->[$x_cat]{'department_category'}, 	$f_department);
			# Set the column width for columns 1, 2, 3 and 4
			$worksheet->set_column(1, 1, 25);
			$worksheet->set_column(2, 2, 25);
			$worksheet->set_column(3, 3, 15);
			$worksheet->set_column(4, 4, 15);
			$worksheet->set_column(5, 5, 15);
			$worksheet->set_column(6, 6, 15);
			$worksheet->set_column(7, 7, 4);
			$worksheet->set_column(8, 8, 15);
			$worksheet->set_column(9, 9, 15);
			$worksheet->set_column(10, 10, 15);
			$worksheet->set_column(11, 11, 15);
			$worksheet->set_column(12, 12, 15);
			$worksheet->set_column(13, 13, 10);
			$worksheet->set_column(14, 14, 10);
			$worksheet->set_column(15, 15, 10);
			$worksheet->set_column(16, 16, 10);
			$worksheet->set_column(17, 17, 10);
			$worksheet->set_column(18, 18, 10);
		
			$head_line++;
		
			$worksheet->write($head_line, 1, 'LAST NAME', 	$header);
			$worksheet->write($head_line, 2, 'NAME',		$header);
			$worksheet->write($head_line, 3, 'PASS #' , 	$header);
			$worksheet->write($head_line, 4, 'POSITION', 	$header);
			$worksheet->write($head_line, 5, 'DEPARTMENT', 	$header);
			$worksheet->write($head_line, 6, 'COUNTRY', 	$header);
			$worksheet->write($head_line, 7, 'G', 	$header);
			$worksheet->write($head_line, 8, 'ROOM', 	$header);
			$worksheet->write($head_line, 9, 'PORT', 	$header);
			$worksheet->write($head_line, 10, 'HOTEL', 	$header);
			$worksheet->write($head_line, 11, 'IN', 	$header);
			$worksheet->write($head_line, 12, 'OUT', 	$header);
			$worksheet->write($head_line, 13, 'ROOM', 	$header);
			$worksheet->write($head_line, 14, 'LUNCH', 	$header);
			$worksheet->write($head_line, 15, 'DINNER', 	$header);
			$worksheet->write($head_line, 16, 'ROOM', 	$header);
			$worksheet->write($head_line, 17, 'MEAL', 	$header);
			$worksheet->write($head_line, 18, 'ROE', 	$header);
			$worksheet->write($head_line, 19, 'Amount USD', 	$header);
			
			$rec_line = $head_line + 1;	
			my $moneda = ""; 
			$total;
			for (my $x=0; $x < $cant; $x++)
			{
				# Armo Linea
				
				(my $meal, my $room) = $object->getHotelMeal($id_crw_mov, $id_cliente, $id_categoria, $id_operacion, $arreglo->[$x]{'id'});
				
				my $hotel = $arreglo->[$x]{'hotel'};
				
				$hotel =~ s/\s*\([^)]*\)//g;
				
				$worksheet->write($rec_line, 1, uc(trim($arreglo->[$x]{'last_name'})), $f_text);
				$worksheet->write($rec_line, 2, uc(trim($arreglo->[$x]{'name'})), $f_text);
				$worksheet->write($rec_line, 3, uc(trim($arreglo->[$x]{'pass_number'})), $f_text);
				$worksheet->write($rec_line, 4, uc(trim($arreglo->[$x]{'position'})), $f_text);
				$worksheet->write($rec_line, 5, uc(trim($arreglo->[$x]{'department'})), $f_text);
				$worksheet->write($rec_line, 6, uc(trim($object->getCountryEn($arreglo->[$x]{'country'}))), $f_text);
				$worksheet->write($rec_line, 7, uc(trim($arreglo->[$x]{'g'})), $f_text);
				$worksheet->write($rec_line, 8, uc(trim($arreglo->[$x]{'room_size'})), $f_text);
				$worksheet->write($rec_line, 9, uc(trim($arreglo->[$x]{'port'})), $f_text_center);
				$worksheet->write($rec_line, 10, uc(trim($hotel)), $f_text);
				$worksheet->write($rec_line, 11, $arreglo->[$x]{'entrada'}, $f_date);
				$worksheet->write($rec_line, 12, $arreglo->[$x]{'salida'}, $f_date);
				$worksheet->write($rec_line, 13, uc(trim($arreglo->[$x]{'room_number'})), $f_text_center);
				$worksheet->write($rec_line, 14, uc(trim($arreglo->[$x]{'lunch'})), $f_text_center);
				$worksheet->write($rec_line, 15, uc(trim($arreglo->[$x]{'dinner'})), $f_text_center);
				$worksheet->write($rec_line, 16, $room, $f_text_right);
				$worksheet->write($rec_line, 17, $meal, $f_text_right);
				$worksheet->write($rec_line, 18, $q_rec->{'cotizacion'}, $f_text_right);
		
				$worksheet->write($rec_line, 19, $arreglo->[$x]{'monto_usd'}, $f_price);
		
				
				my $total_fila;
				
				if ($arreglo->[$x]{'monto_usd'}){
					$total_fila = $arreglo->[$x]{'monto_usd'};
				}
				
				
				$total = $total + $total_fila; 
				$rec_line += 1;
			} # Fin del detalle de movimientos
				
				$rec_line += 2;
		
				my $numero = Std::Numero->new($total);
				my $total_format =$numero->FormatoNumero('DECIMAL',2);
				
				$worksheet->write($rec_line, 18, 'SUB TOTAL', $f_subtotal);
				$worksheet->write($rec_line, 19, $total_format, $f_subtotal);
				$rec_line += 1;
				$worksheet->write($rec_line, 18, 'FEDERAL TAX LAW 25.413', $f_subtotal);
				$worksheet->write($rec_line, 19, '0.21', $f_subtotal);
				$rec_line += 1;
				
				my $numero = Std::Numero->new($total_format * 1.21);
				my $total_format =$numero->FormatoNumero('DECIMAL',2);
	
				$worksheet->write($rec_line, 18, 'TOTAL', $f_total);
				$worksheet->write($rec_line, 19, $total_format, $f_total);
				
				$head_line = $rec_line + 1;
		}
	}

	my $queryst="";
	$queryst.=" SELECT *
	FROM nav_crw_hotel
	
	WHERE id_crw_mov =  '".$id_crw_mov."' and TRIM(UPPER(department)) not in (select TRIM(UPPER(department)) from nav_clients_departments_categories where id_client = '".$id_cliente."'  )
	
	order by room_number, last_name
	
	";
	
	$Std::Config::debugging_digikol->ShowOnDebug('query hotel:  ' . $queryst . '<br>'); 
	
	my $query		= Std::Query->new($object->{'CONEXION'});
	$query->querymultiple($queryst);
	my $arreglo	= $query->getfilas();
	my $cant   	= $query->getcantfilas();	

	if ($cant > 0){

		if ($cant_cat > 0){
			$worksheet->write($head_line, 1, 'DEP. OTHERS', 	$f_department);
		}		# Set the column width for columns 1, 2, 3 and 4
		$worksheet->set_column(1, 1, 25);
		$worksheet->set_column(2, 2, 25);
		$worksheet->set_column(3, 3, 15);
		$worksheet->set_column(4, 4, 15);
		$worksheet->set_column(5, 5, 15);
		$worksheet->set_column(6, 6, 15);
		$worksheet->set_column(7, 7, 4);
		$worksheet->set_column(8, 8, 15);
		$worksheet->set_column(9, 9, 15);
		$worksheet->set_column(10, 10, 15);
		$worksheet->set_column(11, 11, 15);
		$worksheet->set_column(12, 12, 15);
		$worksheet->set_column(13, 13, 10);
		$worksheet->set_column(14, 14, 10);
		$worksheet->set_column(15, 15, 10);
		$worksheet->set_column(16, 16, 10);
		$worksheet->set_column(17, 17, 10);
		$worksheet->set_column(18, 18, 10);
	
		$head_line++;
	
		$worksheet->write($head_line, 1, 'LAST NAME', 	$header);
		$worksheet->write($head_line, 2, 'NAME',		$header);
		$worksheet->write($head_line, 3, 'PASS #' , 	$header);
		$worksheet->write($head_line, 4, 'POSITION', 	$header);
		$worksheet->write($head_line, 5, 'DEPARTMENT', 	$header);
		$worksheet->write($head_line, 6, 'COUNTRY', 	$header);
		$worksheet->write($head_line, 7, 'G', 	$header);
		$worksheet->write($head_line, 8, 'ROOM', 	$header);
		$worksheet->write($head_line, 9, 'PORT', 	$header);
		$worksheet->write($head_line, 10, 'HOTEL', 	$header);
		$worksheet->write($head_line, 11, 'IN', 	$header);
		$worksheet->write($head_line, 12, 'OUT', 	$header);
		$worksheet->write($head_line, 13, 'ROOM', 	$header);
		$worksheet->write($head_line, 14, 'LUNCH', 	$header);
		$worksheet->write($head_line, 15, 'DINNER', 	$header);
		$worksheet->write($head_line, 16, 'ROOM', 	$header);
		$worksheet->write($head_line, 17, 'MEAL', 	$header);
		$worksheet->write($head_line, 18, 'ROE', 	$header);
		$worksheet->write($head_line, 19, 'Amount USD', 	$header);
		
		$rec_line = $head_line + 1;	
		my $moneda = ""; 
		$total;
		for (my $x=0; $x < $cant; $x++)
		{
			# Armo Linea
			
			(my $meal, my $room) = $object->getHotelMeal($id_crw_mov, $id_cliente, $id_categoria, $id_operacion, $arreglo->[$x]{'id'});
			
			my $hotel = $arreglo->[$x]{'hotel'};
			
			$hotel =~ s/\s*\([^)]*\)//g;
			
			$worksheet->write($rec_line, 1, uc(trim($arreglo->[$x]{'last_name'})), $f_text);
			$worksheet->write($rec_line, 2, uc(trim($arreglo->[$x]{'name'})), $f_text);
			$worksheet->write($rec_line, 3, uc(trim($arreglo->[$x]{'pass_number'})), $f_text);
			$worksheet->write($rec_line, 4, uc(trim($arreglo->[$x]{'position'})), $f_text);
			$worksheet->write($rec_line, 5, uc(trim($arreglo->[$x]{'department'})), $f_text);
			$worksheet->write($rec_line, 6, uc(trim($object->getCountryEn($arreglo->[$x]{'country'}))), $f_text);
			$worksheet->write($rec_line, 7, uc(trim($arreglo->[$x]{'g'})), $f_text);
			$worksheet->write($rec_line, 8, uc(trim($arreglo->[$x]{'room_size'})), $f_text);
			$worksheet->write($rec_line, 9, uc(trim($arreglo->[$x]{'port'})), $f_text_center);
			$worksheet->write($rec_line, 10, uc(trim($hotel)), $f_text);
			$worksheet->write($rec_line, 11, $arreglo->[$x]{'entrada'}, $f_date);
			$worksheet->write($rec_line, 12, $arreglo->[$x]{'salida'}, $f_date);
			$worksheet->write($rec_line, 13, uc(trim($arreglo->[$x]{'room_number'})), $f_text_center);
			$worksheet->write($rec_line, 14, uc(trim($arreglo->[$x]{'lunch'})), $f_text_center);
			$worksheet->write($rec_line, 15, uc(trim($arreglo->[$x]{'dinner'})), $f_text_center);
			$worksheet->write($rec_line, 16, $room, $f_text_right);
			$worksheet->write($rec_line, 17, $meal, $f_text_right);
			$worksheet->write($rec_line, 18, $q_rec->{'cotizacion'}, $f_text_right);
	
			$worksheet->write($rec_line, 19, $arreglo->[$x]{'monto_usd'}, $f_price);
	
			
			my $total_fila;
			
			if ($arreglo->[$x]{'monto_usd'}){
				$total_fila = $arreglo->[$x]{'monto_usd'};
			}
			
			
			$total = $total + $total_fila; 
			$rec_line += 1;
		} # Fin del detalle de movimientos
			
			$rec_line += 2;
	
			my $numero = Std::Numero->new($total);
			my $total_format =$numero->FormatoNumero('DECIMAL',2);
			
			$worksheet->write($rec_line, 18, 'SUB TOTAL', $f_subtotal);
			$worksheet->write($rec_line, 19, $total_format, $f_subtotal);
			$rec_line += 1;
			$worksheet->write($rec_line, 18, 'FEDERAL TAX LAW 25.413', $f_subtotal);
			$worksheet->write($rec_line, 19, '0.21', $f_subtotal);
			$rec_line += 1;
			
			my $numero = Std::Numero->new($total_format * 1.21);
			my $total_format =$numero->FormatoNumero('DECIMAL',2);
			
			$worksheet->write($rec_line, 18, 'TOTAL', $f_total);
			$worksheet->write($rec_line, 19, $total_format, $f_total);
			
			$head_line = $rec_line + 1;
	}
	
	# Cierro el Archivo Excel 
	$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;


}


sub generateXlRates() {
	my $object			= shift;
	my $id_categoria	= shift;
	my $id_operacion	= shift;
	my $id_cliente		= shift;
	
	my $sep_campo		    = ";";
	my $sep_registro	    = "\n";
	
    
    my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "";
	
	my $query= Std::Query->new($object->{'CONEXION'});
	
	my $fechaaux	= Std::Fecha->new();

	my $queryst="";
	$queryst.=" SELECT c.id_crw_mov, o.cotizacion, p.descripcion as puerto, b.nombre as buque, ".$fechaaux->getSqlServerSelect('fecha_salida_real', 'fecha_salida_real') ."
				FROM nav_crw_mov_cab c
				JOIN isa_operaciones_cab o on c.id_operacion = o.id_operacion
				JOIN isa_operaciones_puertos op on o.id_operacion = op.id_operacion and op.parada = 1
				JOIN isa_puertos p on op.id_puerto = p.id_puerto
				JOIN isa_buques b on o.id_buque = b.id_buque
				
				where c.id_categoria in (1,2) and c.id_operacion = '".$id_operacion."' 
				order by c.id_categoria
				";
	
	my $q_rec 			= $query->queryrecord($queryst);
	
	my $query		= Std::Query->new($object->{'CONEXION'});
	$query->querymultiple($queryst);
	my $arreglo	= $query->getfilas();
	my $cant   	= $query->getcantfilas();	
	
	my $id_crw_mov1	= $arreglo->[0]{'id_crw_mov'};
	my $id_crw_mov2	= $arreglo->[1]{'id_crw_mov'};

	$Std::Config::debugging_digikol->ShowOnDebug('query cabecera:  ' . $queryst . '<br>'); 
	
	
	
	

	
	$file_name = "CrewRates". $$ . ".xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	open F_LOG, "> ../../log/valorisation.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
    # Create a new workbook and add a worksheet
	my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

    my $workbook  = Spreadsheet::WriteExcel->new($archivo);
    my $worksheet = $workbook->add_worksheet();
	
	my $gris = $workbook->set_custom_color(40, 242, 242, 242);
	
	# Agrego el Encabezado
    # Create a format for the column headings
    my $header = $workbook->add_format();
    $header->set_bold();
    $header->set_size(12);
	$header->set_border(2);
	$header->set_border_color('black');
	$header->set_bg_color('silver');
	$header->set_align('center');
	$header->set_text_wrap();
	$header->set_align('vcenter');

	
    # Create a format vessel
    my $f_vessel = $workbook->add_format();
    $f_vessel->set_bold();
    $f_vessel->set_size(22);
	$f_vessel->set_top(1);

    # Create a format for the stock f_price_total
    my $f_price_total = $workbook->add_format();
    $f_price_total->set_size(10);
    $f_price_total->set_align('right');
    $f_price_total->set_num_format('0.00');
    $f_price_total->set_bold();
	
	

    # Create a format titulo
    my $titulo = $workbook->add_format();
    $titulo->set_bold();
    $titulo->set_size(10);

   # Create a format titulo
    my $titulo_gris = $workbook->add_format();
    $titulo_gris->set_bold();
    $titulo_gris->set_size(10);
	$titulo_gris->set_bg_color($gris);

    # Create a format titulo_borde
    my $titulo_borde_gris = $workbook->add_format();
    $titulo_borde_gris->set_bold();
    $titulo_borde_gris->set_size(10);
	$titulo_borde_gris->set_bottom(1);
	$titulo_borde_gris->set_bg_color($gris);

    # Create a format titulo_borde
    my $titulo_borde_gris_izq = $workbook->add_format();
    $titulo_borde_gris_izq->set_bold();
    $titulo_borde_gris_izq->set_size(10);
	$titulo_borde_gris_izq->set_bottom(1);
	$titulo_borde_gris_izq->set_bg_color($gris);
	$titulo_borde_gris_izq->set_align('left');
	
    # Create a format titulo_borde
    my $titulo_borde = $workbook->add_format();
    $titulo_borde->set_bold();
    $titulo_borde->set_size(10);
	$titulo_borde->set_bottom(1);

    # Create a format vessel_name
    my $f_vessel_name = $workbook->add_format();
    $f_vessel_name->set_bold();
    $f_vessel_name->set_size(22);
	$f_vessel_name->set_top(1);
	$f_vessel_name->set_bg_color($gris);

    # Create a format vessel_name
    my $f_vessel_next = $workbook->add_format();
    $f_vessel_next->set_bold();
    $f_vessel_next->set_size(22);
	$f_vessel_next->set_top(1);


	##$f_vessel_name->set_bg_color('silver');
	
    # Create a format for the stock price
    my $f_price_head = $workbook->add_format();
    $f_price_head->set_bold();
    $f_price_head->set_size(10);
    $f_price_head->set_align('right');
    $f_price_head->set_num_format('0.00');
	$f_price_head->set_border(2);
	$f_price_head->set_border_color('black');
	$f_price_head->set_bg_color('silver');
	
    # Create a format for the stock price
    my $f_text = $workbook->add_format();
    $f_text->set_size(10);
    $f_text->set_align('left');
	$f_text->set_border(1);
	$f_text->set_border_color('black');

    # Create a format for the f_text_center
    my $f_text_center = $workbook->add_format();
    $f_text_center->set_size(10);
    $f_text_center->set_align('center');
	$f_text_center->set_border(1);
	$f_text_center->set_border_color('black');

    # Create a format for the f_text_right
    my $f_text_right = $workbook->add_format();
    $f_text_right->set_size(10);
    $f_text_right->set_align('right');
	$f_text_right->set_border(1);
	$f_text_right->set_border_color('black');
	
    # Create a format for the stock price
    my $f_price = $workbook->add_format();
    $f_price->set_size(10);
    $f_price->set_align('right');
    $f_price->set_num_format('0.00');
	$f_price->set_border(1);
	$f_price->set_border_color('black');

 		
    # Create a format for the stock volume
    my $f_date = $workbook->add_format();
    $f_date->set_size(10);
    $f_date->set_align('left');
    $f_date->set_num_format('dd.mm.yyyy');
	$f_date->set_border(1);
	$f_date->set_border_color('black');
	
	my $f_department = $workbook->add_format();
	$f_department->set_size(10);
	$f_department->set_align('left');
	$f_department->set_border(1);
	$f_department->set_border_color('black');
	$f_department->set_bold();
	$f_department->set_color('white');
	$f_department->set_bg_color('black');
	
    # Create a format subtotal
    my $f_subtotal = $workbook->add_format();
    $f_subtotal->set_size(10);
	$f_subtotal->set_align('right');

    # Create a format total
    my $f_total = $workbook->add_format();
    $f_total->set_bold();
    $f_total->set_size(11);
	$f_total->set_align('right');
	
	##$worksheet->insert_image('E1', $Std::Config::unidad_disco.'/Servidor/isa/public_html/share/grafs/logoNAV.jpg', 0, 0, 1.75, 1.5);
	$worksheet->insert_image('C1', $Std::Config::unidad_disco.'/Servidor/isa/public_html/share/grafs/logoNAVxls.png', 0, 0, 0.5, 0.5);
		
	$worksheet->write(10, 1, $q_rec->{'puerto'}.' PORT', 	$titulo);
	
	$worksheet->write(12, 1, 'VESSEL:', 	$f_vessel);
	$worksheet->write(12, 2, $q_rec->{'buque'}, 	$f_vessel_name);
	$worksheet->write(12, 3, '', 	$f_vessel_name);
	$worksheet->write(12, 4, '', 	$f_vessel_next);
	$worksheet->write(12, 5, '', 	$f_vessel_next);
	$worksheet->write(12, 6, '', 	$f_vessel_next);
	$worksheet->write(12, 7, '', 	$f_vessel_next);
	$worksheet->write(13, 1, 'SAILED:', 	$titulo);
	$worksheet->write(13, 2, $q_rec->{'fecha_salida_real'}, 	$titulo_gris);
	$worksheet->write(13, 3, '', 	$titulo_gris);
	$worksheet->write(14, 1, 'RATE OF EXCHANGE:', 	$titulo_borde);
	$worksheet->write(14, 2, $q_rec->{'cotizacion'}, 	$titulo_borde_gris_izq);
	$worksheet->write(14, 3, '', 	$titulo_borde_gris);
	$worksheet->write(14, 4, '', 	$titulo_borde);
	$worksheet->write(14, 5, '', 	$titulo_borde);
	$worksheet->write(14, 6, '', 	$titulo_borde);
	$worksheet->write(14, 7, '', 	$titulo_borde);



	$worksheet->write(17, 1, 'CREW HANDLING FEE', 	$titulo);



	my $rec_line;
	my $total;
	my $head_line = 19;


		my $queryst="";
		$queryst.=" SELECT * , case when id_crw_mov = '".$id_crw_mov1."' then 'OFF' else 'ON' end as type
	
		FROM nav_crw_immigration
		
		
		WHERE id_crw_mov in  ('".$id_crw_mov1."','".$id_crw_mov2."') 
		order by type desc, last_name
		";
		
		##	order by case when status = 'CREW' then '1'
		##			ELSE status end
		##			, last_name, id
		$Std::Config::debugging_digikol->ShowOnDebug('query visa:  ' . $queryst . '<br>'); 
		
		my $query		= Std::Query->new($object->{'CONEXION'});
		$query->querymultiple($queryst);
		my $arreglo	= $query->getfilas();
		my $cant   	= $query->getcantfilas();	
			
		if ($cant > 0){
	
			# Set the column width for columns 1, 2, 3 and 4
			$worksheet->set_column(1, 1, 25);
			$worksheet->set_column(2, 2, 25);
			$worksheet->set_column(3, 3, 20);
			$worksheet->set_column(4, 4, 20);
			$worksheet->set_column(5, 5, 20);
			$worksheet->set_column(6, 6, 20);
			$worksheet->set_column(7, 7, 10);
		
			$head_line++;

			$worksheet->write($head_line, 1, 'TYPE', 	$header);
			$worksheet->write($head_line, 2, 'LAST NAME', 	$header);
			$worksheet->write($head_line, 3, 'NAME',		$header);
			$worksheet->write($head_line, 4, 'PASS #' , 		$header);
			$worksheet->write($head_line, 5, 'POSITION', 		$header);
			$worksheet->write($head_line, 6, 'DEPARTMENT', 		$header);
			$worksheet->write($head_line, 7, 'Amount USD', 	$header);	
		
			$rec_line = $head_line + 1;	
			my $moneda = ""; 
			my $total;
			for (my $x=0; $x < $cant; $x++)
			{
				# Armo Linea
				
				$worksheet->write($rec_line, 1, uc(trim($arreglo->[$x]{'type'})), $f_text);
				$worksheet->write($rec_line, 2, uc(trim($arreglo->[$x]{'last_name'})), $f_text);
				$worksheet->write($rec_line, 3, uc(trim($arreglo->[$x]{'name'})), $f_text);
				$worksheet->write($rec_line, 4, uc(trim($arreglo->[$x]{'pass_number'})), $f_text);
				$worksheet->write($rec_line, 5, uc(trim($arreglo->[$x]{'position'})), $f_text);
				$worksheet->write($rec_line, 6, uc(trim($arreglo->[$x]{'department'})), $f_text);
				$worksheet->write($rec_line, 7, $arreglo->[$x]{'monto_crw_rate'}, $f_price);
		
				
				my $total_fila;
				
				if ($arreglo->[$x]{'monto_usd'}){
					$total_fila = $arreglo->[$x]{'monto_usd'};
				}
				
				
				$total = $total + $total_fila; 
				$rec_line += 1;
			} # Fin del detalle de movimientos
				
			$rec_line += 2;
			
			my $numero = Std::Numero->new($total);
			my $total_format =$numero->FormatoNumero('DECIMAL',2);
			
			$worksheet->write($rec_line, 6, 'SUB TOTAL', $f_subtotal);
			$worksheet->write($rec_line, 7, $total_format, $f_subtotal);
			$rec_line += 1;
			$worksheet->write($rec_line, 6, 'FEDERAL TAX LAW 25.413', $f_subtotal);
			$worksheet->write($rec_line, 7, '0.21', $f_subtotal);
			$rec_line += 1;
			
			my $numero = Std::Numero->new($total_format * 1.21);
			my $total_format =$numero->FormatoNumero('DECIMAL',2);
			
			$worksheet->write($rec_line, 6, 'TOTAL', $f_total);
			$worksheet->write($rec_line, 7, $total_format, $f_total);
	
			$head_line = $rec_line + 1;

		}
	
	
	
	$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;


}


sub generateXlsRoyal() {
	my $object			= shift;
	my $id_operacion	= shift;
	my $id_cliente		= shift;
	my $on_off 			= shift;
	
	my $sep_campo		    = ";";
	my $sep_registro	    = "\n";
	
    
    my $listado_html	="";		
    my $txt_errores = "";
	my $file_name = "";
	
	my $query= Std::Query->new($object->{'CONEXION'});
	
	my $fechaaux	= Std::Fecha->new();

	$file_name = "Royal_Upload_". $$ . ".xls";
	
	$Std::Config::debugging_digikol->ShowOnDebug('  ARMO ARCHIVO ' . '<br>');
	
	open F_LOG, "> ../../log/valorisation.log ";
	
	# Creo los formatos de los campos 
	## Cliclo x detalle de movimientos 
	
	# Creo el Archivo Excel  
    # Create a new workbook and add a worksheet
	my $archivo   = $Ope::Config::dirarchivosexcel  .  $file_name;

    my $workbook  = Spreadsheet::WriteExcel->new($archivo);
    my $worksheet = $workbook->add_worksheet();
	 
	my $azul_marino = $workbook->set_custom_color(40, 0, 51, 102);
	
	# Agrego el Encabezado
    # Create a format for the column headings
    my $header = $workbook->add_format();
    $header->set_bold();
    $header->set_size(10);
	$header->set_border(2);
	$header->set_border_color('black');
	$header->set_bg_color($azul_marino);
	$header->set_color('white');
	$header->set_align('center');
	$header->set_text_wrap();
	
    # Create a format titulo
    my $titulo = $workbook->add_format();
    $titulo->set_bold();
    $titulo->set_size(10);
	
    # Create a format titulo_borde
    my $titulo_borde = $workbook->add_format();
    $titulo_borde->set_bold();
    $titulo_borde->set_size(10);
	$titulo_borde->set_bottom(1);

    # Create a format for the stock price
    my $f_price_head = $workbook->add_format();
    $f_price_head->set_bold();
    $f_price_head->set_size(10);
    $f_price_head->set_align('right');
    $f_price_head->set_num_format('0.00');
	$f_price_head->set_border(2);
	$f_price_head->set_border_color('black');
	$f_price_head->set_bg_color('silver');
	
    # Create a format for the stock price
    my $f_text = $workbook->add_format();
    $f_text->set_size(10);
    $f_text->set_align('left');
	$f_text->set_border(1);
	$f_text->set_border_color('black');

    # Create a format for the stock price
    my $f_price = $workbook->add_format();
    $f_price->set_size(10);
    $f_price->set_align('right');
    $f_price->set_num_format('0.00');
	$f_price->set_border(1);
	$f_price->set_border_color('black');

 		
    # Create a format for the stock volume
    my $f_date = $workbook->add_format();
    $f_date->set_size(10);
    $f_date->set_align('left');
    $f_date->set_num_format('dd.mm.yyyy');
	$f_date->set_border(1);
	$f_date->set_border_color('black');
	
	


	$worksheet->write(0, 0, 'Expense', 	$header);
    $worksheet->write(0, 1, 'Service Begin Date',		$header);
	$worksheet->write(0, 2, 'Service End Date' , 		$header);
    $worksheet->write(0, 3, 'Employee ID', 		$header);
    $worksheet->write(0, 4, 'Unit Measure', 		$header);
    $worksheet->write(0, 5, 'Trip #', 		$header);
	$worksheet->write(0, 6, 'Total', 	$header);
	
		
    # Set the column width for columns 1, 2, 3 and 
    $worksheet->set_column(0, 0, 25);
    $worksheet->set_column(1, 1, 25);
	$worksheet->set_column(2, 2, 25);
	$worksheet->set_column(3, 3, 20);
	$worksheet->set_column(4, 4, 20);
    $worksheet->set_column(5, 5, 20);
    $worksheet->set_column(6, 6, 20);

	
	my $head_line = 1;
	
	my $id_categorie;

	if ($on_off eq 'ON'){
		$id_categorie = 2;
	}else{
		$id_categorie = 1;
	}
	my $queryst="";
	$queryst.=" SELECT d.*, CONVERT(varchar(10), fecha_entrada_real, 110) as fecha_entrada_real, CONVERT(varchar(10), fecha_salida_real, 110) as fecha_salida_real, o.id_operacion, op.id_puerto
				FROM nav_crw_mov_cab c
				JOIN isa_operaciones_cab o on c.id_operacion = o.id_operacion
				JOIN isa_operaciones_puertos op on o.id_operacion = op.id_operacion and op.parada = 1
				JOIN nav_crw_immigration d on c .id_crw_mov = d.id_crw_mov

				where c.id_categoria = '".$id_categorie."' and c.id_operacion = '".$id_operacion."'
				 
	";
	$Std::Config::debugging_digikol->ShowOnDebug('query visa:  ' . $queryst . '<br>'); 
	
	my $query		= Std::Query->new($object->{'CONEXION'});
	$query->querymultiple($queryst);
	my $arreglo	= $query->getfilas();
	my $cant   	= $query->getcantfilas();	
		
		
	my $moneda = ""; 
	my $total;
	
	my $fecha_entrada_real = $arreglo->[0]{'fecha_entrada_real'};
	my $fecha_salida_real = $arreglo->[0]{'fecha_salida_real'};
	
	my $puerto = $arreglo->[0]{'id_puerto'};
	
	for (my $x=0; $x <= $cant; $x++)
	{
		# Armo Linea
		
		if ($arreglo->[$x]{'monto_usd'} > 0) {
		
			$worksheet->write($head_line, 0, 'Immigration Fees', $f_text);
			$worksheet->write($head_line, 1, $fecha_entrada_real, $f_text);
			$worksheet->write($head_line, 2, $fecha_salida_real, $f_text);
			$worksheet->write($head_line, 3, $arreglo->[$x]{'e_id'}, $f_text);
			$worksheet->write($head_line, 4, 'per Person', $f_text);
			$worksheet->write($head_line, 5, '', $f_text);
			$worksheet->write($head_line, 6, $arreglo->[$x]{'monto_usd'}, $f_text);
	
			$head_line += 1;
		
		}

	} # Fin del detalle de movimientos

	
	my $id_categorie;

	if ($on_off eq 'ON'){
		$id_categorie = 2;
	}else{
		$id_categorie = 1;
	}
	my $queryst="";
	$queryst.=" SELECT d.*, CONVERT(varchar(10), fecha_entrada_real, 110) as fecha_entrada_real , CONVERT(varchar(10), fecha_salida_real, 110) as fecha_salida_real 
				FROM nav_crw_mov_cab c
				JOIN isa_operaciones_cab o on c.id_operacion = o.id_operacion
				JOIN isa_operaciones_puertos op on o.id_operacion = op.id_operacion and op.parada = 1
				JOIN nav_crw_immigration d on c .id_crw_mov = d.id_crw_mov
				
				where c.id_categoria = '".$id_categorie."' and c.id_operacion = '".$id_operacion."'
	
	";
	$Std::Config::debugging_digikol->ShowOnDebug('query visa:  ' . $queryst . '<br>'); 
	
	my $query		= Std::Query->new($object->{'CONEXION'});
	$query->querymultiple($queryst);
	my $arreglo	= $query->getfilas();
	my $cant   	= $query->getcantfilas();	
		
		
	my $moneda = ""; 
	my $total;
	for (my $x=0; $x <= $cant; $x++)
	{
		# Armo Linea

		if ($arreglo->[$x]{'monto_crw_rate'} > 0) {

			$worksheet->write($head_line, 0, 'Immigration Processing', $f_text);
			$worksheet->write($head_line, 1, $fecha_entrada_real, $f_text);
			$worksheet->write($head_line, 2, $fecha_salida_real, $f_text);
			$worksheet->write($head_line, 3, $arreglo->[$x]{'e_id'}, $f_text);
			$worksheet->write($head_line, 4, 'per Person', $f_text);
			$worksheet->write($head_line, 5, '', $f_text);
			$worksheet->write($head_line, 6, $arreglo->[$x]{'monto_crw_rate'}, $f_text);
	
	
			$head_line += 1;
		}

	} # Fin del detalle de movimientos


	my $id_categorie;

	if ($on_off eq 'ON'){
		$id_categorie = 4;
	}else{
		$id_categorie = 5;
	}
	my $queryst="";
	$queryst.=" SELECT d.*, fecha
				FROM nav_crw_mov_cab c
				JOIN isa_operaciones_cab o on c.id_operacion = o.id_operacion
				JOIN isa_operaciones_puertos op on o.id_operacion = op.id_operacion and op.parada = 1
				JOIN nav_crw_trf d on c .id_crw_mov = d.id_crw_mov
				
				where c.id_categoria = '".$id_categorie."' and c.id_operacion = '".$id_operacion."'
	
	";
	$Std::Config::debugging_digikol->ShowOnDebug('query trf xls :  ' . $queryst . '<br>'); 
	
	my $query		= Std::Query->new($object->{'CONEXION'});
	$query->querymultiple($queryst);
	my $arreglo	= $query->getfilas();
	my $cant   	= $query->getcantfilas();	
		
		
	my $moneda = ""; 
	my $total;
	for (my $x=0; $x <= $cant; $x++)
	{
		# Armo Linea
		my $unit_measure;
		my $route;


		if ($arreglo->[$x]{'monto_route'} > 0) {
			
			if ($puerto eq 'ARUSH'){
				
				$unit_measure = 'Sedan(Flat fee)';
				
			}else{

				# if ($arreglo->[$x]{'qty_pax'} > 2) {
					# $unit_measure = 'Van(per pax)';
				# }else{
					# $unit_measure = 'Sedan(Flat fee)';
				# }
				if ($arreglo->[$x]{'qty_pax'} > 6) {
					$unit_measure = 'Mini Coach(per pax)';
				}elsif ($arreglo->[$x]{'qty_pax'} > 2 and $arreglo->[$x]{'qty_pax'} < 7) {
					$unit_measure = 'Van(per pax)';
				} else{
					$unit_measure = 'Sedan(Flat fee)';
				}
			}

		if ($arreglo->[$x]{'route'} eq 'TRF AEP-HTL' or
			$arreglo->[$x]{'route'} eq 'TRF EZE-HTL' or
			$arreglo->[$x]{'route'} eq 'TRF HTL-AEP' or
			$arreglo->[$x]{'route'} eq 'TRF HTL-EZE' or
			$arreglo->[$x]{'route'} eq 'TRF HTL-PMY' or
			$arreglo->[$x]{'route'} eq 'TRF HTL-REL' or
			$arreglo->[$x]{'route'} eq 'TRF HTL-USH' or
			$arreglo->[$x]{'route'} eq 'TRF PMY-HTL' or
			$arreglo->[$x]{'route'} eq 'TRF REL-HTL' or
			$arreglo->[$x]{'route'} eq 'TRF USH-HTL')  {
				
				$route = 'Airport to/from Hotel';
			}
			
			elsif 
			
			($arreglo->[$x]{'route'} eq 'TRF AEP-PTO' or
			$arreglo->[$x]{'route'} eq 'TRF EZE-PTO' or
			$arreglo->[$x]{'route'} eq 'TRF PMY-PTO' or
			$arreglo->[$x]{'route'} eq 'TRF PTO-AEP' or
			$arreglo->[$x]{'route'} eq 'TRF PTO-EZE' or
			$arreglo->[$x]{'route'} eq 'TRF PTO-PMY' or
			$arreglo->[$x]{'route'} eq 'TRF PTO-REL' or
			$arreglo->[$x]{'route'} eq 'TRF PTO-USH' or
			$arreglo->[$x]{'route'} eq 'TRF REL-PTO' or
			$arreglo->[$x]{'route'} eq 'TRF USH-PTO') {
		
				$route = 'Airport to/from Ship';
		
			}
		
			elsif 
			
			($arreglo->[$x]{'route'} eq 'TRF HTL-PTO' or
			$arreglo->[$x]{'route'} eq 'TRF PTO-HTL') {
		
				$route = 'Ship to/from Hotel';
		
			}

			my $fecha = $arreglo->[$x]{'fecha'};
			$fecha =~ s{^(\d{4})-(\d{2})-(\d{2})$}{$2-$3-$1};

			my $monto_route = $arreglo->[$x]{'monto_route'}; 
			
	 		my $numero = Std::Numero->new($monto_route);
			$monto_route=$numero->FormatoNumero('DECIMAL',2);
			$worksheet->write($head_line, 0, 'Transportation: '.$route, $f_text);
			$worksheet->write($head_line, 1, $fecha, $f_date);
			$worksheet->write($head_line, 2, $fecha, $f_date);
			$worksheet->write($head_line, 3, $arreglo->[$x]{'e_id'}, $f_text);
			$worksheet->write($head_line, 4, $unit_measure, $f_text);
			$worksheet->write($head_line, 5, $arreglo->[$x]{'trip_number'}, $f_text);
			$worksheet->write($head_line, 6, $monto_route, $f_text);
	
	
			$head_line += 1;
		
		}
		
		
		
		if ($arreglo->[$x]{'monto_delay'} > 0) {

			my $fecha = $arreglo->[$x]{'fecha'};
			$fecha =~ s{^(\d{4})-(\d{2})-(\d{2})$}{$2-$3-$1};


			
			my $monto_delay = $arreglo->[$x]{'monto_delay'};
			
			my $numero = Std::Numero->new($monto_delay);
			$monto_delay=$numero->FormatoNumero('DECIMAL',2);												
		
			$worksheet->write($head_line, 0, 'Transportation Waiting Time: '.$route, $f_text);
			$worksheet->write($head_line, 1, $fecha, $f_text);
			$worksheet->write($head_line, 2, $fecha, $f_text);
			$worksheet->write($head_line, 3, $arreglo->[$x]{'e_id'}, $f_text);
			$worksheet->write($head_line, 4, $unit_measure, $f_text);
			$worksheet->write($head_line, 5, $arreglo->[$x]{'trip_number'}, $f_text);
			$worksheet->write($head_line, 6, $monto_delay, $f_text);
	
	
			$head_line += 1;
		
		}


	}		

	my $id_categorie;

	if ($on_off eq 'ON'){
		$id_categorie = 6;
	}else{
		$id_categorie = 7;
	}
	my $queryst="";
	$queryst.=" SELECT d.*, CONVERT(varchar(10), d.entrada, 110) as entrada ,  CONVERT(varchar(10), d.salida, 110) as salida 
				FROM nav_crw_mov_cab c
				JOIN isa_operaciones_cab o on c.id_operacion = o.id_operacion
				JOIN isa_operaciones_puertos op on o.id_operacion = op.id_operacion and op.parada = 1
				JOIN nav_crw_hotel d on c .id_crw_mov = d.id_crw_mov
				
				where c.id_categoria = '".$id_categorie."' and c.id_operacion = '".$id_operacion."'
	
	";
	$Std::Config::debugging_digikol->ShowOnDebug('query visa:  ' . $queryst . '<br>'); 
	
	my $query		= Std::Query->new($object->{'CONEXION'});
	$query->querymultiple($queryst);
	my $arreglo	= $query->getfilas();
	my $cant   	= $query->getcantfilas();	
		
		
	my $rec_line = $head_line + 1;	
	my $moneda = ""; 
	my $total;
	for (my $x=0; $x <= $cant; $x++)
	{
				# Armo Linea

		if ($arreglo->[$x]{'monto_room'} > 0) {
			
			my $room_occupancy;
			
			if ($arreglo->[$x]{'room_size'} eq 'DOUBLE MALE' or $arreglo->[$x]{'room_size'} eq 'DOUBLE COUPLE' or $arreglo->[$x]{'room_size'} eq 'DOUBLE FEMALE'){
				$room_occupancy = 'Double Occupancy';
			}else {
				$room_occupancy = 'Single Occupancy';
			}

			
			my $entrada = $arreglo->[$x]{'entrada'};
			##$entrada =~ s/-/\//g;

			my $salida = $arreglo->[$x]{'salida'};
			##$salida =~ s/-/\//g;

			my $monto_room = $arreglo->[$x]{'monto_room'};
			
			my $numero = Std::Numero->new($monto_room);
			$monto_room=$numero->FormatoNumero('DECIMAL',2);
			$worksheet->write($head_line, 0, 'Hotel Stay: '.$room_occupancy, $f_text);
			$worksheet->write($head_line, 1, $entrada, $f_text);
			$worksheet->write($head_line, 2, $salida, $f_text);
			$worksheet->write($head_line, 3, $arreglo->[$x]{'e_id'}, $f_text);
			$worksheet->write($head_line, 4, 'per Night', $f_text);
			$worksheet->write($head_line, 5, '', $f_text);
			$worksheet->write($head_line, 6, $monto_room, $f_text);
	
	
			$head_line += 1;
		
		}
		
		if ($arreglo->[$x]{'monto_meal'} > 0) {

			my $unit_measure;

			if ($arreglo->[$x]{'voucher'} eq '50'){
				$unit_measure = 'Increased Meal';
			}else{
				$unit_measure = 'Standard Meal';
			}
			
			my $entrada = $arreglo->[$x]{'entrada'};
			##$entrada =~ s/-/\//g;

			my $salida = $arreglo->[$x]{'salida'};
			##$salida =~ s/-/\//g;
			
			my $monto_meal = $arreglo->[$x]{'monto_meal'};
			
			my $numero = Std::Numero->new($monto_meal);
			$monto_meal=$numero->FormatoNumero('DECIMAL',2);
			$worksheet->write($head_line, 0, 'Meal: Sign On/Off Crew', $f_text);
			$worksheet->write($head_line, 1, $entrada, $f_text);
			$worksheet->write($head_line, 2, $salida, $f_text);
			$worksheet->write($head_line, 3, $arreglo->[$x]{'e_id'}, $f_text);
			$worksheet->write($head_line, 4, $unit_measure, $f_text);
			$worksheet->write($head_line, 5, '', $f_text);
			$worksheet->write($head_line, 6, $monto_meal, $f_text);
	
	
			$head_line += 1;
		
		}

	}
	
	
	if ($on_off eq 'ON'){

		my $id_categorie = 3;
		
		my $queryst="";
		$queryst.=" SELECT d.*
					FROM nav_crw_mov_cab c
					JOIN isa_operaciones_cab o on c.id_operacion = o.id_operacion
					JOIN nav_crw_visas d on c .id_crw_mov = d.id_crw_mov
					
					where c.id_categoria = '".$id_categorie."' and c.id_operacion = '".$id_operacion."'
		
		";
		$Std::Config::debugging_digikol->ShowOnDebug('query visa:  ' . $queryst . '<br>'); 
		
		my $query		= Std::Query->new($object->{'CONEXION'});
		$query->querymultiple($queryst);
		my $arreglo	= $query->getfilas();
		my $cant   	= $query->getcantfilas();	
			
			
		my $moneda = ""; 
		my $total;
		for (my $x=0; $x <= $cant; $x++)
		{
			# Armo Linea

		if ($arreglo->[$x]{'monto_usd'}) {
			
			my $monto_usd = $arreglo->[$x]{'monto_usd'};
			
			my $numero = Std::Numero->new($monto_usd);
			$monto_usd=$numero->FormatoNumero('DECIMAL',2);
			$worksheet->write($head_line, 0, 'Visa', $f_text);
			$worksheet->write($head_line, 1, $fecha_entrada_real, $f_text);
			$worksheet->write($head_line, 2, $fecha_salida_real, $f_text);
			$worksheet->write($head_line, 3, $arreglo->[$x]{'e_id'}, $f_text);
			$worksheet->write($head_line, 4, 'Flat Fee', $f_text);
			$worksheet->write($head_line, 5, '', $f_text);
			$worksheet->write($head_line, 6, $monto_usd, $f_text);

	
			$head_line += 1;
		}
		
		}
	
	}
	
	my $porcentaje;
	
	if ($puerto eq 'ARBUE'){
		$porcentaje = '0.012';
	}else{
		$porcentaje = '0.024';
	}
	
	if ($on_off eq 'ON'){
		
		(my $arreglo_e_id, my $cant_e_id) = $object->getEIdsOn($id_operacion);
		
		for (my $x_e_id=0; $x_e_id <= $cant_e_id; $x_e_id++)
		{	
			if ($arreglo_e_id->[$x_e_id]{'e_id'} ne '') {
				my $monto = ($arreglo_e_id->[$x_e_id]{'monto_usd'} + $arreglo_e_id->[$x_e_id]{'monto_crw_rate'} + $arreglo_e_id->[$x_e_id]{'monto_route'} + $arreglo_e_id->[$x_e_id]{'monto_delay'} + $arreglo_e_id->[$x_e_id]{'monto_room'} + $arreglo_e_id->[$x_e_id]{'monto_meal'} ) * $porcentaje;
				
				
				#$fecha_entrada_real =~ s/-/\//g;
				#$fecha_salida_real =~ s/-/\//g;
				
				my $numero = Std::Numero->new($monto);
				$monto=$numero->FormatoNumero('DECIMAL',2);
				$worksheet->write($head_line, 0, 'Miscellaneous Charges', $f_text);
				$worksheet->write($head_line, 1, $fecha_entrada_real, $f_text);
				$worksheet->write($head_line, 2, $fecha_salida_real, $f_text);
				$worksheet->write($head_line, 3, $arreglo_e_id->[$x_e_id]{'e_id'}, $f_text);
				$worksheet->write($head_line, 4, 'per Person', $f_text);
				$worksheet->write($head_line, 5, '', $f_text);
				$worksheet->write($head_line, 6, $monto, $f_text);
				
				$head_line += 1;
			}
			
		
		}
	}else{
		
		(my $arreglo_e_id, my $cant_e_id) = $object->getEIdsOff($id_operacion);
		
		for (my $x_e_id=0; $x_e_id <= $cant_e_id; $x_e_id++)
		{	
		
		
		
			if ($arreglo_e_id->[$x_e_id]{'e_id'} ne '') {
	
				my $monto = (($arreglo_e_id->[$x_e_id]{'monto_usd'} + $arreglo_e_id->[$x_e_id]{'monto_crw_rate'} + $arreglo_e_id->[$x_e_id]{'monto_route'} + $arreglo_e_id->[$x_e_id]{'monto_delay'} + $arreglo_e_id->[$x_e_id]{'monto_room'} + $arreglo_e_id->[$x_e_id]{'monto_meal'} + $arreglo_e_id->[$x_e_id]{'monto_errand_upon'} ) * $porcentaje) + $arreglo_e_id->[$x_e_id]{'monto_errand_upon'};
				
				#$fecha_entrada_real =~ s/-/\//g;
				#$fecha_salida_real =~ s/-/\//g;
				
				my $numero = Std::Numero->new($monto);
				$monto=$numero->FormatoNumero('DECIMAL',2);
				$worksheet->write($head_line, 0, 'Miscellaneous Charges', $f_text);
				$worksheet->write($head_line, 1, $fecha_entrada_real, $f_text);
				$worksheet->write($head_line, 2, $fecha_salida_real, $f_text);
				$worksheet->write($head_line, 3, $arreglo_e_id->[$x_e_id]{'e_id'}, $f_text);
				$worksheet->write($head_line, 4, 'per Person', $f_text);
				$worksheet->write($head_line, 5, '', $f_text);
				$worksheet->write($head_line, 6, $monto, $f_text);
				
				$head_line += 1;
			
			}
		
		}
		
	}
	
	
	# Cierro el Archivo Excel 
	$workbook->close();	
	
	print F_LOG "============================================================================================\n"; 
	print F_LOG "Fin ejecución \n"; 
	print F_LOG "============================================================================================\n"; 
	close F_LOG;
	return $file_name;


}

sub comboEstadoFiles{

	my $object	= shift;
	my $campo	= shift;
	
	
	my $comboregla= Std::ComboOpciones->new('status',$campo);
	
	$comboregla->addopcion('0','Open');
	$comboregla->addopcion('1','Closed');

	return $comboregla;
}

sub comboValorised{

	my $object	= shift;
	my $campo	= shift; 
	
	
	my $comboregla= Std::ComboOpciones->new('valorised',$campo);
	
	$comboregla->addopcion('0','No');
	$comboregla->addopcion('1','Yes');

	return $comboregla;
}

sub checkQtyPax () {
	my $object		= shift;
	my $id_crw_mov 	= shift;

	my $query = Std::Query->new($object->{'CONEXION'});
	my $queryst="";
	$queryst.=" SELECT id_crw_mov, qty_pax, trip_number, count(trip_number)
				FROM nav_crw_trf c
				where id_crw_mov =  '".$id_crw_mov."' 
				group by id_crw_mov, qty_pax, trip_number having qty_pax <> (select count(trip_number) from nav_crw_trf where id_crw_mov = '".$id_crw_mov."' and trip_number = c.trip_number)
				
				";
	
	$query->querymultiple($queryst);
	
	my $arreglo	= $query->getfilas();
	my $cant  	= $query->getcantfilas();	
	
	my $mensaje; 
	
	for (my $x=0; $x<$cant; $x++){
		$mensaje .= "The QTY PAX (".$arreglo->[$x]{'qty_pax'}.") does not match the number of rows for trip number ".$arreglo->[$x]{'trip_number'}." <br> ";
	}
	
	return $mensaje;
}

sub getTarifaErrand () {
	my $object		= shift;
	my $id_cliente 	= shift;

	my $query = Std::Query->new($object->{'CONEXION'});
	my $queryst="";
	$queryst.=" SELECT importe
				FROM nav_tarifaVenta_det d
				join nav_tarifaVenta_cab c on c.id_tarifario = d.id_tarifario
				join nav_transportation_routes r on r.id_route = d.id_route
				where r.cod_route =  'TRF PTO-EZE' and d.id_metric = 'CAR' and c.cod_client = '".$id_cliente."' 
			
				";
	
	$query->querymultiple($queryst);

	my $q_rec 		= $query->queryrecord($queryst);
	my $importe 	= $q_rec->{'importe'};
	
	return $importe;
}

sub getCountryEn () {
	my $object 		= shift;
	my $country_es	= shift;
	
	my $query   	 = Std::Query->new( $object->{'CONEXION'} );
	
	my $queryst="";
	$queryst.=" SELECT pais_en
				FROM nav_paises 
				where pais_es = '".$country_es."' ";
	
	my $q_rec 	= $query->queryrecord($queryst);
	
	my $country;
	if ($q_rec->{'pais_en'}){
		$country = $q_rec->{'pais_en'};
	}else{
		$country = $country_es;
	}
	
	return $country;
}


sub getHotelMeal {
	
	my $object			= shift;
	my $id_crw_mov		= shift;
	my $id_cliente		= shift;
	my $id_categoria	= shift;
	my $id_operacion	= shift;
	my $id				= shift;

	my $query = Std::Query->new($object->{'CONEXION'}); 

	my $mensaje = "";
	
	my $q = "";
	$q .="SELECT i.id, last_name, status, room_size, room_number, voucher, port, lunch, dinner, DATEDIFF(DAY, entrada, salida) as nights, id_season
	FROM nav_crw_hotel i
	left join nav_seasons s on entrada between s.date_from and s.date_to
	
	where id_crw_mov = '".$id_crw_mov."' and i.id = '".$id."' ";
	
	
	
	$Std::Config::debugging_digikol->ShowOnDebug('query hotel MEAL ROOM -> ' . $q . "<br> ");            

	$query->querymultiple($q);
	
	my $arreglo	= $query->getfilas();
	my $cant  	= $query->getcantfilas();

	my $hotel;
	my $meal;
	
    for (my $x=0; $x<$cant; $x++){
		
		$object->setProperty( 'id_season', $arreglo->[$x]{'id_season'} );

		if (!$arreglo->[$x]{'room_size'}){
			$mensaje .= "There is no room size specified for passenger: \"".$arreglo->[$x]{'last_name'}."\"<br> ";
			return $mensaje;	 
		}
		if (!$arreglo->[$x]{'port'}){
			$mensaje .= "There is no port specified for passenger: \"".$arreglo->[$x]{'last_name'}."\"<br> ";
			return $mensaje;	 
		}
	
		my $cant_guests = $object->getCantGuests($arreglo->[$x]{'room_number'}, 'nav_crw_hotel', $id_crw_mov);
	
		
		$hotel = $object->getMontoItem($Crw::Config::room,$id_cliente,$id_categoria,$id_operacion,'','',$arreglo->[$x]{'room_size'}, $arreglo->[$x]{'port'}, $arreglo->[$x]{'voucher'});
		
		$meal = $object->getMontoItem($Crw::Config::meal,$id_cliente,$id_categoria,$id_operacion,'','',$arreglo->[$x]{'room_size'}, $arreglo->[$x]{'port'}, $arreglo->[$x]{'voucher'});
		
		my $cant_meals = $arreglo->[$x]{'dinner'} + $arreglo->[$x]{'lunch'};
		
		$hotel = $hotel / $cant_guests;
		

		
		$meal = $meal * $cant_meals;
		$hotel = $hotel * $arreglo->[$x]{'nights'};
		  
		my $numero = Std::Numero->new($meal);
		$meal=$numero->FormatoNumero('DECIMAL',2);
		
		my $numero = Std::Numero->new($hotel);
		$hotel=$numero->FormatoNumero('DECIMAL',2);
				
	}	
	
	
	return $meal, $hotel;
	
}

sub  trim { 

	my $s = shift; 
	$s =~ s/^\s+|\s+$//g; 
	return $s;
}

sub getEIdsOn {

	my $object			= shift;
	my $id_operacion	= shift;
	
	my $queryst="";
	$queryst.="
				select e_id, sum(monto_usd) as monto_usd, sum(monto_crw_rate) as monto_crw_rate, sum(monto_route) as monto_route, 
				sum(monto_delay) as monto_delay  , sum(monto_room) as monto_room, sum(monto_meal) as monto_meal

				from 

				(

				SELECT e_id, monto_usd, monto_crw_rate, 0 as monto_route, 0 as monto_delay, 0 as monto_room , 0 as monto_meal
				FROM nav_crw_mov_cab c
				JOIN isa_operaciones_cab o on c.id_operacion = o.id_operacion

				JOIN nav_crw_immigration d on c .id_crw_mov = d.id_crw_mov
				
				where c.id_categoria = '2' and c.id_operacion = '".$id_operacion."'
				
				union				
				
				SELECT e_id, 0 as monto_usd, '0' as monto_crw_rate, monto_route, monto_delay, 0 as monto_room , 0 as monto_meal

				FROM nav_crw_mov_cab c
				JOIN isa_operaciones_cab o on c.id_operacion = o.id_operacion

				JOIN nav_crw_trf d on c .id_crw_mov = d.id_crw_mov
				
				where c.id_categoria = '4' and c.id_operacion = '".$id_operacion."'
				
				
				union				
				
				SELECT e_id, 0 as monto_usd, '0' as monto_crw_rate, 0 as monto_route, 0 as monto_delay, monto_room , monto_meal

				FROM nav_crw_mov_cab c
				JOIN isa_operaciones_cab o on c.id_operacion = o.id_operacion
				
				JOIN nav_crw_hotel d on c .id_crw_mov = d.id_crw_mov
				
				where c.id_categoria = '6' and c.id_operacion = '".$id_operacion."'

				union 
	
				SELECT e_id, monto_usd, '0' as monto_crw_rate, 0 as monto_route, 0 as monto_delay, 0 as monto_room , 0 as monto_meal
					FROM nav_crw_mov_cab c
					JOIN isa_operaciones_cab o on c.id_operacion = o.id_operacion
					JOIN nav_crw_visas d on c .id_crw_mov = d.id_crw_mov
					
					where c.id_categoria = '3' and c.id_operacion = '".$id_operacion."'
					


				)
				a
				group by e_id
				order by e_id
				
				";
				
				
	$Std::Config::debugging_digikol->ShowOnDebug('query e_id:  ' . $queryst . '<br>'); 
	
	my $query		= Std::Query->new($object->{'CONEXION'});
	$query->querymultiple($queryst);
	my $arreglo	= $query->getfilas();
	my $cant   	= $query->getcantfilas();	
		

	return $arreglo, $cant;

}

sub getEIdsOff {

	my $object			= shift;
	my $id_operacion	= shift;
	
	my $queryst="";
	$queryst.="
			select e_id, sum(monto_usd) as monto_usd, sum(monto_crw_rate) as monto_crw_rate, sum(monto_route) as monto_route, 
				sum(monto_delay) as monto_delay  , sum(monto_room) as monto_room, sum(monto_meal) as monto_meal, sum(monto_errand_upon) as monto_errand_upon

				from 

				(

				SELECT e_id, monto_usd, monto_crw_rate, 0 as monto_route, 0 as monto_delay, 0 as monto_room , 0 as monto_meal, monto_errand_upon
				FROM nav_crw_mov_cab c
				JOIN isa_operaciones_cab o on c.id_operacion = o.id_operacion

				JOIN nav_crw_immigration d on c .id_crw_mov = d.id_crw_mov
				
				where c.id_categoria = '1' and c.id_operacion = '".$id_operacion."'
				
				union				
				
				SELECT e_id, 0 as monto_usd, '0' as monto_crw_rate, monto_route, monto_delay, 0 as monto_room , 0 as monto_meal, 0 as monto_errand_upon

				FROM nav_crw_mov_cab c
				JOIN isa_operaciones_cab o on c.id_operacion = o.id_operacion

				JOIN nav_crw_trf d on c .id_crw_mov = d.id_crw_mov
				
				where c.id_categoria = '5' and c.id_operacion = '".$id_operacion."'
				
				
				union				
				
				SELECT e_id, 0 as monto_usd, '0' as monto_crw_rate, 0 as monto_route, 0 as monto_delay, monto_room , monto_meal, 0 as monto_errand_upon

				FROM nav_crw_mov_cab c
				JOIN isa_operaciones_cab o on c.id_operacion = o.id_operacion
				
				JOIN nav_crw_hotel d on c .id_crw_mov = d.id_crw_mov
				
				where c.id_categoria = '7' and c.id_operacion = '".$id_operacion."'

				)
				a
				group by e_id
				order by e_id
				
		";
				
				
	$Std::Config::debugging_digikol->ShowOnDebug('query e_id:  ' . $queryst . '<br>'); 
	
	my $query		= Std::Query->new($object->{'CONEXION'});
	$query->querymultiple($queryst);
	my $arreglo	= $query->getfilas();
	my $cant   	= $query->getcantfilas();	
		

	return $arreglo, $cant;

}

1;
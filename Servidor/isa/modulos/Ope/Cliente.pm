#!/usr/bin/perl 
##############################################################################
# Nombre Clase: 	Cliente
# Ubicación:		Ope
# Descripción: 		Administra Clientes
#
# Version:				1.00
# Fecha de Release:		05/09/2007
# Autor:				Diego Arcusin
##############################################################################
package Ope::Cliente;
use strict;

use Ope::Sucursal;
use Ope::Operacion;

sub new {
	my $class        	= shift;
	my $conexion     	= shift;
	my $id_sucursal		= shift;
	my $id_cliente		= shift;

	my $object = {};

	bless $object, $class;
	$object->setProperty( 'CONEXION', $conexion );

	if ( $id_cliente ne "" && $id_sucursal ne "" ) {
		$object->getDatosCliente($id_cliente, $id_sucursal);
	}
	else {
		$object->inicializoCliente();
	}

	return $object;
}

sub getDatosCliente {
	my $object      	= shift;
	my $id_cliente		= shift;
	my $id_sucursal		= shift;

	my $sucursal_aux = Ope::Sucursal->new($object->{'CONEXION'}, $id_sucursal);
	
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $queryst="";
	$queryst.=" SELECT ";
	$queryst.=" c." .  $Tango::Config::campo_id_cliente  . " as id_cliente, ";
	$queryst.=" c." .  $Tango::Config::campo_cod_cliente . " as codigo_cliente, ";
	$queryst.=" c." .  $Tango::Config::campo_desc_cliente . " as nombre_cliente, ";
	$queryst.=" c.DOMICILIO  as domicilio,  ";
	$queryst.=" c.LOCALIDAD  as localidad,  ";
	$queryst.=" gva01.ID_GVA01  as ID_GVA01,  ";										 
	$queryst.=" id_direccion_entrega   ";
	$queryst.=" FROM " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablaclientes . " c ";
	$queryst.="    LEFT JOIN " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablacli_direntrega . " ON ( habitual = 'S' AND cod_cliente = cod_client COLLATE  Modern_Spanish_CI_AI ) ";
	$queryst.="    LEFT JOIN " . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablacli_condventa. " gva01 ON (  c.COND_VTA = gva01.COND_VTA ) ";																																				   
	$queryst.=" WHERE c." . $Tango::Config::campo_id_cliente . " = " . $id_cliente . " ";
$Std::Config::debugging_digikol->ShowOnDebug('get datos cliente :'
											. $queryst	. '... <br>');	
	
	my $query_rec = $query->queryrecord($queryst);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	$object->setProperty('codigo_cliente',		$query_rec->{'codigo_cliente'} );
	$object->setProperty('codigo',		   		$query_rec->{'id_cliente'} );
	$object->setProperty('descripcion', 	  	$query_rec->{'nombre_cliente'} );
	$object->setProperty('domicilio', 	  		$query_rec->{'domicilio'} );
	$object->setProperty('localidad', 	  		$query_rec->{'localidad'} );
	$object->setProperty('id_sucursal', 	  	$id_sucursal );
	$object->setProperty('COD_CLIENT', 	  		$query_rec->{'codigo_cliente'}  );
	$object->setProperty('ID_GVA01', 	  		$query_rec->{'ID_GVA01'}  );															   
	$object->setProperty('id_direccion_entrega',$query_rec->{'id_direccion_entrega'}  );
	

	return 1;
}

sub inicializoCliente{
	my $object = shift;

	$object->setProperty( 'codigo',   			   '' );
	$object->setProperty( 'codigo_cliente',   			   '' );
	$object->setProperty( 'descripcion',          '' );
	$object->setProperty( 'id_sucursal',          '' );

	return 1;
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

sub GetComboClientes {
	my $object			= shift;
	my $id_operacion	= shift;
	my $id_cliente_sel  = shift;
	my $id_sucursal		= shift;
	
	$Std::Config::debugging_digikol->ShowOnDebug('En getcomboCLIENTE --> ID CLIENTE DE ENTRADA: '
											. $id_cliente_sel
											. '... <br>');

	my $sucursal_aux = Ope::Sucursal->new($object->{'CONEXION'}, $id_sucursal);
	###my $operacion_aux = Ope::Operacion->new($object->{'CONEXION'}, $id_operacion);
	
	$Std::Config::debugging_digikol->ShowOnDebug('En getcomboCLIENTE --> ID SUCURSAL: '
											. $sucursal_aux->getProperty('id_sucursal')	. '... <br>');	
							
	
	my $tabla = $sucursal_aux->getProperty('nombre_db') . "." 
					. $sucursal_aux->getProperty('schema_db') . ".";
	#===========================================
	# Traigo el Cliente
	#===========================================
	my $queryst="";
	$queryst.=" SELECT ";
	$queryst.=" "  . $Tango::Config::campo_id_cliente . " as codigo_cliente, ";
	$queryst.=" "  . $Tango::Config::campo_desc_cliente . " as nombre_cliente ";
	$queryst.=" FROM " . $tabla . $Tango::Config::tablaclientes . " ";
	$queryst.=" WHERE " . $Tango::Config::tablaclientes . ".fecha_inha  = '1800-01-01 00:00:00.000' ";
	$queryst.=" ORDER BY " . $Tango::Config::campo_desc_cliente;
		$Std::Config::debugging_digikol->ShowOnDebug('query getcomboCLIENTE :'
											. $queryst	. '... <br>');			

	my $query = Std::Query->new($object->{'CONEXION'});
	$query->querymultiple($queryst);		
	my $arreglo	    = $query->getfilas();		   
	my $cantreg   	= $query->getcantfilas();
	
	# if ( $id_cliente_sel )
	# {	
		# if (  $id_sucursal ne $operacion_aux->getProperty('id_sucursal') )
		# {
			# $Std::Config::debugging_digikol->ShowOnDebug('En getcomboCLIENTE --> Sucursales distintas... <br>');
			## La sucursal no es la misma entonces no es válido el codigo de cliente.
			# my $cliente_aux = Ope::Cliente->new($object->{'CONEXION'}, 
										# $operacion_aux->getProperty('id_sucursal'),
										# $operacion_aux->getProperty('id_cliente'));
			# $Std::Config::debugging_digikol->ShowOnDebug('En getcomboCLIENTE --> CLIENTE ' . 
											# $cliente_aux->getProperty('codigo_cliente')  . '... <br>');							
			# $object->getDatosFromCod($cliente_aux->getProperty('codigo_cliente'), $id_sucursal);
			# $Std::Config::debugging_digikol->ShowOnDebug('En getcomboCLIENTE --> ID_CLIENTE FINAL ' . 
											# $object->getProperty('codigo')  . '... <br>');
			# $id_cliente_sel = $object->getProperty('codigo');
			# $id_cliente_sel = "";
			
										
		# }
	# }	

	my $combotipo= Std::ComboOpciones->new('id_cliente',$id_cliente_sel); 

    for (my $x_reg =0; $x_reg <$cantreg; $x_reg++)
	 {
		$combotipo->addopcion($arreglo->[$x_reg]{'codigo_cliente'},
						$arreglo->[$x_reg]{'nombre_cliente'});
	 }
	 
	return $combotipo;
}

sub getDatosFromCod {
	my $object       = shift;
	my $cod_cliente = shift;
	my $id_sucursal	= shift;
	

	if (!$id_sucursal)
		{ $id_sucursal = $object->getProperty('id_sucursal'); }
		
	my $sucursal_aux = Ope::Sucursal->new($object->{'CONEXION'}, $id_sucursal);
	
	my $query      = Std::Query->new( $object->{'CONEXION'} );
	my $query_stmt = "";
	my $queryst="";
	$queryst.=" SELECT ";
	$queryst.=" " . $Tango::Config::campo_id_cliente . " as id_cliente, ";
	$queryst.=" " . $Tango::Config::campo_desc_cliente . " as nombre_cliente, ";
	$queryst.=" " . $Tango::Config::campo_cod_cliente . " as COD_CLIENT ";
	$queryst.=" FROM "  . $sucursal_aux->getProperty('dblink') . $Tango::Config::tablaclientes . " ";
	$queryst.=" WHERE " . $Tango::Config::campo_cod_cliente . " = '" . $cod_cliente . "' ";

	$Std::Config::debugging_digikol->ShowOnDebug('Query Clientes GetDatosFromCod: ' . $queryst . '<br>');

	my $query_rec = $query->queryrecord($queryst);

	#=======================================
	# Asigno Datos al resto de los campos
	#=======================================
	$object->setProperty( 'codigo',		   		$query_rec->{'id_cliente'} );
	$object->setProperty( 'descripcion', 	  	$query_rec->{'nombre_cliente'} );
	$object->setProperty( 'COD_CLIENT',		 	$query_rec->{'COD_CLIENT'} );

	return 1;
}
1;
